"""
DRF ViewSets for RBAC Admin API
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from django.db import transaction

from .models import Permission, Role, RolePermission, UserRole
from .serializers import (
    PermissionSerializer,
    RoleSerializer, RoleListSerializer, AssignPermissionsSerializer,
    UserSerializer, UserListSerializer, SetRoleSerializer, ResetPasswordSerializer,
    UserRoleSerializer
)
from .permissions import IsAdminModuleAccess, clear_user_permission_cache

User = get_user_model()


class PermissionViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing permissions (read-only).
    
    list: Get all permissions
    retrieve: Get a specific permission
    """
    queryset = Permission.objects.all().order_by('module_key', 'section_key', 'action')
    serializer_class = PermissionSerializer
    permission_classes = [IsAuthenticated, IsAdminModuleAccess]
    filterset_fields = ['module_key', 'section_key', 'action']
    search_fields = ['code', 'name', 'description']
    ordering_fields = ['module_key', 'section_key', 'action', 'created_at']


class RoleViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing roles.
    
    list: Get all roles
    create: Create a new role
    retrieve: Get a specific role
    update: Update a role
    destroy: Delete a role (only non-system roles)
    assign_permissions: Assign permissions to a role
    """
    queryset = Role.objects.all().prefetch_related('permissions')
    permission_classes = [IsAuthenticated, IsAdminModuleAccess]
    filterset_fields = ['is_system_role']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return RoleListSerializer
        return RoleSerializer
    
    def perform_create(self, serializer):
        """Set updated_by when creating"""
        serializer.save(updated_by=self.request.user)
    
    def perform_update(self, serializer):
        """Set updated_by when updating"""
        serializer.save(updated_by=self.request.user)
    
    def destroy(self, request, *args, **kwargs):
        """Prevent deletion of system roles"""
        instance = self.get_object()
        if instance.is_system_role:
            return Response(
                {"detail": "No se pueden eliminar roles del sistema"},
                status=status.HTTP_400_BAD_REQUEST
            )
        return super().destroy(request, *args, **kwargs)
    
    @action(detail=True, methods=['post'])
    def assign_permissions(self, request, pk=None):
        """
        Assign permissions to a role.
        
        POST /api/v1/admin/roles/{id}/assign-permissions/
        Body: {"permission_ids": [1, 2, 3, ...]}
        """
        role = self.get_object()
        serializer = AssignPermissionsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        permission_ids = serializer.validated_data['permission_ids']
        permissions = Permission.objects.filter(id__in=permission_ids)
        
        with transaction.atomic():
            # Clear existing permissions
            RolePermission.objects.filter(role=role).delete()
            
            # Add new permissions
            role_permissions = [
                RolePermission(
                    role=role,
                    permission=perm,
                    granted_by=request.user
                )
                for perm in permissions
            ]
            RolePermission.objects.bulk_create(role_permissions)
            
            # Clear cache for all users with this role
            user_ids = UserRole.objects.filter(
                role=role,
                is_active=True
            ).values_list('user_id', flat=True)
            
            for user_id in user_ids:
                clear_user_permission_cache(user_id)
        
        return Response({
            "detail": f"Se asignaron {len(permissions)} permisos al rol {role.name}",
            "permission_count": len(permissions)
        })


class UserViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing users.
    
    list: Get all users
    create: Create a new user
    retrieve: Get a specific user
    update: Update a user
    destroy: Deactivate a user
    set_role: Assign a role to a user
    reset_password: Reset user password
    """
    queryset = User.objects.all().prefetch_related('user_roles__role')
    permission_classes = [IsAuthenticated, IsAdminModuleAccess]
    search_fields = ['username', 'email', 'first_name', 'last_name']
    filterset_fields = ['is_active', 'is_staff']
    ordering_fields = ['username', 'email', 'date_joined']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return UserListSerializer
        return UserSerializer
    
    def destroy(self, request, *args, **kwargs):
        """Deactivate user instead of deleting"""
        instance = self.get_object()
        instance.is_active = False
        instance.save()
        
        # Deactivate all user roles
        UserRole.objects.filter(user=instance, is_active=True).update(
            is_active=False,
            deactivated_by=request.user
        )
        
        # Clear permission cache
        clear_user_permission_cache(instance.id)
        
        return Response(status=status.HTTP_204_NO_CONTENT)
    
    @action(detail=True, methods=['post'])
    def set_role(self, request, pk=None):
        """
        Assign a role to a user.
        
        POST /api/v1/admin/users/{id}/set-role/
        Body: {
            "role_id": 1,
            "deactivate_others": true  # Optional, default true
        }
        """
        user = self.get_object()
        serializer = SetRoleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        role_id = serializer.validated_data['role_id']
        deactivate_others = serializer.validated_data.get('deactivate_others', True)
        
        role = Role.objects.get(id=role_id)
        
        with transaction.atomic():
            # Deactivate other roles if requested
            if deactivate_others:
                UserRole.objects.filter(
                    user=user,
                    is_active=True
                ).exclude(role_id=role_id).update(
                    is_active=False,
                    deactivated_by=request.user
                )
            
            # Assign new role or reactivate existing
            user_role, created = UserRole.objects.get_or_create(
                user=user,
                role=role,
                defaults={
                    'assigned_by': request.user,
                    'is_active': True
                }
            )
            
            if not created and not user_role.is_active:
                user_role.activate()
            
            # Clear permission cache
            clear_user_permission_cache(user.id)
        
        return Response({
            "detail": f"Rol '{role.name}' asignado a {user.email}",
            "user_role": UserRoleSerializer(user_role).data
        })
    
    @action(detail=True, methods=['post'])
    def reset_password(self, request, pk=None):
        """
        Reset user password.
        
        POST /api/v1/admin/users/{id}/reset-password/
        Body: {
            "new_password": "newpass123",
            "confirm_password": "newpass123"
        }
        """
        user = self.get_object()
        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        new_password = serializer.validated_data['new_password']
        user.set_password(new_password)
        user.save()
        
        return Response({
            "detail": f"Contraseña actualizada para {user.email}"
        })
