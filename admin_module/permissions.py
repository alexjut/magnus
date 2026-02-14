"""
Custom permission classes for RBAC system
"""

from rest_framework import permissions
from django.core.cache import cache
from .models import Permission, UserRole


def has_permission(user, module_key, section_key=None, action='view'):
    """
    Check if user has a specific permission.
    
    Args:
        user: User instance
        module_key: Module identifier (inventory, sales, etc.)
        section_key: Section within module (optional)
        action: Action to perform (view, create, update, delete, etc.)
    
    Returns:
        bool: True if user has permission, False otherwise
    """
    # Superusers bypass all checks
    if user.is_superuser:
        return True
    
    # Build permission code
    if section_key:
        code = f"{module_key}.{section_key}.{action}"
    else:
        code = f"{module_key}.*.{action}"
    
    # Try to get from cache first (5 minute cache)
    cache_key = f"user_perm_{user.id}_{code}"
    cached_result = cache.get(cache_key)
    if cached_result is not None:
        return cached_result
    
    # Get active user roles
    active_role_ids = UserRole.objects.filter(
        user=user,
        is_active=True
    ).values_list('role_id', flat=True)
    
    if not active_role_ids:
        cache.set(cache_key, False, 300)
        return False
    
    # Check if any role has the permission
    has_perm = Permission.objects.filter(
        code=code,
        rolepermission__role_id__in=active_role_ids
    ).exists()
    
    # Cache the result
    cache.set(cache_key, has_perm, 300)
    return has_perm


def get_user_permissions(user):
    """
    Get all permission codes for a user.
    
    Args:
        user: User instance
    
    Returns:
        list: List of permission codes
    """
    if user.is_superuser:
        return list(Permission.objects.values_list('code', flat=True))
    
    # Try cache first
    cache_key = f"user_all_perms_{user.id}"
    cached_perms = cache.get(cache_key)
    if cached_perms is not None:
        return cached_perms
    
    # Get active roles
    active_role_ids = UserRole.objects.filter(
        user=user,
        is_active=True
    ).values_list('role_id', flat=True)
    
    # Get all permissions for these roles
    perms = list(
        Permission.objects.filter(
            rolepermission__role_id__in=active_role_ids
        ).values_list('code', flat=True).distinct()
    )
    
    # Cache for 5 minutes
    cache.set(cache_key, perms, 300)
    return perms


def clear_user_permission_cache(user_id):
    """Clear all cached permissions for a user"""
    # This is a simple implementation
    # In production, you might want to use cache key patterns
    cache.delete_pattern(f"user_perm_{user_id}_*")
    cache.delete(f"user_all_perms_{user_id}")


class IsAdminModuleAccess(permissions.BasePermission):
    """
    Permission class to check if user has access to admin module.
    Requires 'admin.users.view' permission.
    """
    message = "No tienes permisos para acceder al módulo de administración"
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        return has_permission(request.user, 'admin', 'users', 'view')


class HasModulePermission(permissions.BasePermission):
    """
    Permission class to check module-level permission.
    
    Usage:
        permission_classes = [HasModulePermission]
        
        # In view, set:
        module_key = 'inventory'
        required_action = 'view'  # or 'create', 'update', 'delete'
    """
    message = "No tienes permisos para realizar esta acción en este módulo"
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Get module and action from view
        module_key = getattr(view, 'module_key', None)
        
        # Map HTTP methods to actions
        action_map = {
            'GET': 'view',
            'POST': 'create',
            'PUT': 'update',
            'PATCH': 'update',
            'DELETE': 'delete',
        }
        
        required_action = getattr(view, 'required_action', None)
        if not required_action:
            required_action = action_map.get(request.method, 'view')
        
        if not module_key:
            return True  # No module specified, allow
        
        return has_permission(request.user, module_key, None, required_action)


class HasSectionPermission(permissions.BasePermission):
    """
    Permission class to check section-level permission.
    
    Usage:
        permission_classes = [HasSectionPermission]
        
        # In view, set:
        module_key = 'inventory'
        section_key = 'items'
        required_action = 'view'  # or 'create', 'update', 'delete'
    """
    message = "No tienes permisos para realizar esta acción en esta sección"
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Get module, section, and action from view
        module_key = getattr(view, 'module_key', None)
        section_key = getattr(view, 'section_key', None)
        
        # Map HTTP methods to actions
        action_map = {
            'GET': 'view',
            'POST': 'create',
            'PUT': 'update',
            'PATCH': 'update',
            'DELETE': 'delete',
        }
        
        required_action = getattr(view, 'required_action', None)
        if not required_action:
            required_action = action_map.get(request.method, 'view')
        
        if not module_key or not section_key:
            return True  # No module/section specified, allow
        
        return has_permission(request.user, module_key, section_key, required_action)


class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Allow read access to authenticated users,
    but write access only to admin users.
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Read permissions for any authenticated user
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions only for admin
        return has_permission(request.user, 'admin', 'users', 'create')
