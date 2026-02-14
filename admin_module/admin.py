"""
Django Admin configuration for RBAC models
"""

from django.contrib import admin
from .models import Permission, Role, RolePermission, UserRole


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'module_key', 'section_key', 'action', 'created_at')
    list_filter = ('module_key', 'action')
    search_fields = ('code', 'name', 'description')
    readonly_fields = ('created_at',)
    ordering = ('module_key', 'section_key', 'action')
    
    fieldsets = (
        ('Identificación', {
            'fields': ('code', 'name', 'description')
        }),
        ('Estructura', {
            'fields': ('module_key', 'section_key', 'action')
        }),
        ('Metadatos', {
            'fields': ('created_at',)
        }),
    )


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_system_role', 'created_at', 'updated_at')
    list_filter = ('is_system_role', 'created_at')
    search_fields = ('name', 'description')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('name', 'description', 'is_system_role')
        }),
        ('Auditoría', {
            'fields': ('updated_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_readonly_fields(self, request, obj=None):
        """Make is_system_role readonly for existing system roles"""
        readonly = list(super().get_readonly_fields(request, obj))
        if obj and obj.is_system_role:
            readonly.append('is_system_role')
        return readonly
    
    def has_delete_permission(self, request, obj=None):
        """Prevent deletion of system roles"""
        if obj and obj.is_system_role:
            return False
        return super().has_delete_permission(request, obj)


@admin.register(RolePermission)
class RolePermissionAdmin(admin.ModelAdmin):
    list_display = ('role', 'permission', 'granted_at', 'granted_by')
    list_filter = ('role', 'granted_at')
    search_fields = ('role__name', 'permission__code', 'permission__name')
    readonly_fields = ('granted_at', 'granted_by')
    autocomplete_fields = ['role', 'permission']
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('role', 'permission', 'granted_by')


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'is_active', 'assigned_at', 'assigned_by')
    list_filter = ('is_active', 'role', 'assigned_at')
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'role__name')
    readonly_fields = ('assigned_at', 'deactivated_at')
    autocomplete_fields = ['user', 'role']
    
    fieldsets = (
        ('Asignación', {
            'fields': ('user', 'role', 'is_active')
        }),
        ('Auditoría de Asignación', {
            'fields': ('assigned_at', 'assigned_by'),
            'classes': ('collapse',)
        }),
        ('Auditoría de Desactivación', {
            'fields': ('deactivated_at', 'deactivated_by'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('user', 'role', 'assigned_by', 'deactivated_by')
    
    actions = ['activate_roles', 'deactivate_roles']
    
    def activate_roles(self, request, queryset):
        """Bulk activate role assignments"""
        updated = queryset.update(
            is_active=True,
            deactivated_at=None,
            deactivated_by=None
        )
        self.message_user(request, f"{updated} roles activados correctamente.")
    activate_roles.short_description = "Activar roles seleccionados"
    
    def deactivate_roles(self, request, queryset):
        """Bulk deactivate role assignments"""
        from django.utils import timezone
        updated = 0
        for user_role in queryset:
            user_role.deactivate(deactivated_by=request.user)
            updated += 1
        self.message_user(request, f"{updated} roles desactivados correctamente.")
    deactivate_roles.short_description = "Desactivar roles seleccionados"
