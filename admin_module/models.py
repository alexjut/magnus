"""
RBAC Models for Magnus ERP

Implements a complete Role-Based Access Control system with:
- Permissions: Granular permissions (module.section.action)
- Roles: User roles with assigned permissions
- RolePermission: M2M relationship with audit trail
- UserRole: User-role assignment with audit trail
"""

from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.core.exceptions import ValidationError

User = get_user_model()


class Permission(models.Model):
    """
    Granular permission definition.
    
    Permissions follow the structure: {module_key}.{section_key}.{action}
    Examples:
        - inventory.items.create
        - accounting.journal_entries.post
        - admin.users.view
    """
    module_key = models.CharField(
        max_length=50,
        help_text="Module identifier (inventory, sales, quotations, accounting, admin)"
    )
    section_key = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        help_text="Section within module (items, dashboard, etc.)"
    )
    action = models.CharField(
        max_length=20,
        help_text="Action (view, create, update, delete, export, approve, etc.)"
    )
    code = models.CharField(
        max_length=100,
        unique=True,
        help_text="Unique permission code (module.section.action)"
    )
    name = models.CharField(
        max_length=200,
        help_text="Human-readable permission name in Spanish"
    )
    description = models.TextField(
        blank=True,
        help_text="Detailed description of what this permission allows"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'admin_permission'
        verbose_name = 'Permiso'
        verbose_name_plural = 'Permisos'
        ordering = ['module_key', 'section_key', 'action']
        indexes = [
            models.Index(fields=['code'], name='idx_permission_code'),
            models.Index(fields=['module_key'], name='idx_permission_module'),
        ]
    
    def __str__(self):
        return f"{self.code} - {self.name}"
    
    def clean(self):
        """Validate permission code format"""
        if self.section_key:
            expected_code = f"{self.module_key}.{self.section_key}.{self.action}"
        else:
            expected_code = f"{self.module_key}.*.{self.action}"
        
        if self.code != expected_code:
            raise ValidationError(
                f"Permission code must match format. Expected: {expected_code}"
            )
    
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)


class Role(models.Model):
    """
    User role with assigned permissions.
    
    Roles group permissions together for easier management.
    System roles cannot be deleted.
    """
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text="Role name (e.g., Admin, Gerencia, Ventas)"
    )
    description = models.TextField(
        blank=True,
        help_text="Description of role responsibilities"
    )
    permissions = models.ManyToManyField(
        Permission,
        through='RolePermission',
        related_name='roles'
    )
    is_system_role = models.BooleanField(
        default=False,
        help_text="System roles cannot be deleted"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='updated_roles'
    )
    
    class Meta:
        db_table = 'admin_role'
        verbose_name = 'Rol'
        verbose_name_plural = 'Roles'
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    def delete(self, *args, **kwargs):
        """Prevent deletion of system roles"""
        if self.is_system_role:
            raise ValidationError("No se pueden eliminar roles del sistema")
        super().delete(*args, **kwargs)


class RolePermission(models.Model):
    """
    M2M relationship between Role and Permission with audit trail.
    """
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name='role_permissions'
    )
    permission = models.ForeignKey(
        Permission,
        on_delete=models.CASCADE,
        related_name='permission_roles'
    )
    granted_at = models.DateTimeField(auto_now_add=True)
    granted_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='granted_permissions'
    )
    
    class Meta:
        db_table = 'admin_rolepermission'
        verbose_name = 'Permiso de Rol'
        verbose_name_plural = 'Permisos de Roles'
        unique_together = ('role', 'permission')
        indexes = [
            models.Index(fields=['role'], name='idx_roleperm_role'),
        ]
    
    def __str__(self):
        return f"{self.role.name} - {self.permission.code}"


class UserRole(models.Model):
    """
    User role assignment with audit trail.
    
    Users can have multiple roles, but typically have one primary role.
    Inactive role assignments are ignored in permission checks.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='user_roles'
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name='role_users'
    )
    assigned_at = models.DateTimeField(auto_now_add=True)
    assigned_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_user_roles'
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Inactive assignments are ignored"
    )
    deactivated_at = models.DateTimeField(null=True, blank=True)
    deactivated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='deactivated_user_roles'
    )
    
    class Meta:
        db_table = 'admin_userrole'
        verbose_name = 'Rol de Usuario'
        verbose_name_plural = 'Roles de Usuarios'
        unique_together = ('user', 'role')
        indexes = [
            models.Index(
                fields=['user', 'is_active'],
                name='idx_userrole_user_active'
            ),
        ]
    
    def __str__(self):
        status = "Activo" if self.is_active else "Inactivo"
        return f"{self.user.email} - {self.role.name} ({status})"
    
    def deactivate(self, deactivated_by=None):
        """Deactivate this role assignment"""
        self.is_active = False
        self.deactivated_at = timezone.now()
        self.deactivated_by = deactivated_by
        self.save()
    
    def activate(self):
        """Reactivate this role assignment"""
        self.is_active = True
        self.deactivated_at = None
        self.deactivated_by = None
        self.save()
