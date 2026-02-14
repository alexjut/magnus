"""
DRF Serializers for RBAC models
"""

from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Permission, Role, RolePermission, UserRole

User = get_user_model()


class PermissionSerializer(serializers.ModelSerializer):
    """Serializer for Permission model (read-only)"""
    
    class Meta:
        model = Permission
        fields = [
            'id', 'code', 'name', 'description',
            'module_key', 'section_key', 'action',
            'created_at'
        ]
        read_only_fields = fields


class RolePermissionSerializer(serializers.ModelSerializer):
    """Serializer for RolePermission relationship"""
    permission = PermissionSerializer(read_only=True)
    permission_id = serializers.PrimaryKeyRelatedField(
        queryset=Permission.objects.all(),
        source='permission',
        write_only=True
    )
    
    class Meta:
        model = RolePermission
        fields = ['id', 'permission', 'permission_id', 'granted_at', 'granted_by']
        read_only_fields = ['granted_at', 'granted_by']


class RoleSerializer(serializers.ModelSerializer):
    """Serializer for Role model"""
    permissions = PermissionSerializer(many=True, read_only=True)
    permission_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Role
        fields = [
            'id', 'name', 'description', 'is_system_role',
            'permissions', 'permission_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at', 'permission_count']
    
    def get_permission_count(self, obj):
        return obj.permissions.count()
    
    def validate_name(self, value):
        """Ensure role name is unique"""
        if self.instance and self.instance.name == value:
            return value
        if Role.objects.filter(name=value).exists():
            raise serializers.ValidationError("Ya existe un rol con este nombre")
        return value


class RoleListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for role lists"""
    permission_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Role
        fields = ['id', 'name', 'description', 'is_system_role', 'permission_count']
    
    def get_permission_count(self, obj):
        return obj.permissions.count()


class AssignPermissionsSerializer(serializers.Serializer):
    """Serializer for assigning permissions to a role"""
    permission_ids = serializers.ListField(
        child=serializers.IntegerField(),
        allow_empty=False
    )
    
    def validate_permission_ids(self, value):
        """Validate that all permission IDs exist"""
        existing_ids = set(Permission.objects.filter(id__in=value).values_list('id', flat=True))
        invalid_ids = set(value) - existing_ids
        if invalid_ids:
            raise serializers.ValidationError(
                f"Los siguientes IDs de permisos no existen: {invalid_ids}"
            )
        return value


class UserRoleSerializer(serializers.ModelSerializer):
    """Serializer for UserRole relationship"""
    role = RoleListSerializer(read_only=True)
    role_id = serializers.PrimaryKeyRelatedField(
        queryset=Role.objects.all(),
        source='role',
        write_only=True
    )
    
    class Meta:
        model = UserRole
        fields = [
            'id', 'role', 'role_id', 'is_active',
            'assigned_at', 'assigned_by',
            'deactivated_at', 'deactivated_by'
        ]
        read_only_fields = ['assigned_at', 'assigned_by', 'deactivated_at', 'deactivated_by']


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model with roles"""
    roles = serializers.SerializerMethodField()
    active_roles = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'is_active', 'is_staff', 'is_superuser',
            'date_joined', 'last_login',
            'roles', 'active_roles'
        ]
        read_only_fields = ['date_joined', 'last_login']
        extra_kwargs = {
            'password': {'write_only': True}
        }
    
    def get_roles(self, obj):
        """Get all user roles"""
        user_roles = obj.user_roles.select_related('role').all()
        return UserRoleSerializer(user_roles, many=True).data
    
    def get_active_roles(self, obj):
        """Get only active roles"""
        active_roles = obj.user_roles.filter(is_active=True).select_related('role')
        return [ur.role.name for ur in active_roles]
    
    def create(self, validated_data):
        """Create user with hashed password"""
        password = validated_data.pop('password', None)
        user = User(**validated_data)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save()
        return user
    
    def update(self, instance, validated_data):
        """Update user, hash password if provided"""
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class UserListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for user lists"""
    active_roles = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'is_active', 'active_roles'
        ]
    
    def get_active_roles(self, obj):
        """Get active role names"""
        return list(
            obj.user_roles.filter(is_active=True)
            .select_related('role')
            .values_list('role__name', flat=True)
        )


class SetRoleSerializer(serializers.Serializer):
    """Serializer for assigning a role to a user"""
    role_id = serializers.IntegerField()
    deactivate_others = serializers.BooleanField(default=True)
    
    def validate_role_id(self, value):
        """Validate that role exists"""
        if not Role.objects.filter(id=value).exists():
            raise serializers.ValidationError("El rol especificado no existe")
        return value


class ResetPasswordSerializer(serializers.Serializer):
    """Serializer for resetting user password"""
    new_password = serializers.CharField(min_length=8, write_only=True)
    confirm_password = serializers.CharField(min_length=8, write_only=True)
    
    def validate(self, data):
        """Validate that passwords match"""
        if data['new_password'] != data['confirm_password']:
            raise serializers.ValidationError("Las contraseñas no coinciden")
        return data
