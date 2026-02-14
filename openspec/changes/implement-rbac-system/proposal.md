# Change Proposal: User Administration & RBAC Module

**Status**: `proposed`  
**Author**: AI Agent  
**Date**: 2026-01-07  
**Priority**: High  
**Complexity**: High  

---

## Summary

Implement a comprehensive Role-Based Access Control (RBAC) system with a dedicated Administration module for managing users, roles, and permissions. This will enable granular access control across all Magnus ERP modules (Inventory, Sales, Quotations, Accounting) with dynamic UI rendering based on user permissions.

---

## Motivation

### Current State
- Basic JWT authentication exists
- No granular permission system
- All authenticated users have access to all modules
- No way to restrict access by role or department
- Hardcoded module visibility in frontend

### Problems
1. **Security Risk**: All users can access sensitive data (accounting, sales)
2. **No Delegation**: Cannot assign limited roles (e.g., "Inventory Only")
3. **Scalability**: Adding new modules requires frontend code changes
4. **Audit**: Cannot track who has access to what

### Desired State
- Admin can create custom roles with specific permissions
- Users are assigned roles that determine their access
- Frontend dynamically shows only allowed modules/sections
- Backend enforces permissions on all API endpoints
- Full audit trail of permission changes

---

## Technical Design

### 1. Data Model

#### New Models (`admin_module/models.py`)

```python
class Permission(models.Model):
    """Granular permission definition"""
    module_key = models.CharField(max_length=50)  # inventory, sales, quotations, accounting, admin
    section_key = models.CharField(max_length=50, null=True, blank=True)  # dashboard, items, locations, etc.
    action = models.CharField(max_length=20)  # view, create, update, delete, export, approve
    code = models.CharField(max_length=100, unique=True)  # inventory.items.create
    name = models.CharField(max_length=200)  # "Crear Ítems de Inventario"
    description = models.TextField(blank=True)
    
class Role(models.Model):
    """User role with assigned permissions"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    permissions = models.ManyToManyField(Permission, through='RolePermission')
    is_system_role = models.BooleanField(default=False)  # Cannot be deleted
    created_at = models.DateTimeField(auto_now_add=True)
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

class RolePermission(models.Model):
    """M2M relationship with metadata"""
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE)
    granted_at = models.DateTimeField(auto_now_add=True)
    granted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    
    class Meta:
        unique_together = ('role', 'permission')

class UserRole(models.Model):
    """User role assignment"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_roles')
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    assigned_at = models.DateTimeField(auto_now_add=True)
    assigned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='assigned_roles')
    is_active = models.BooleanField(default=True)
    
    class Meta:
        unique_together = ('user', 'role')
```

### 2. Permission Structure

```python
PERMISSION_STRUCTURE = {
    'inventory': {
        'dashboard': ['view'],
        'items': ['view', 'create', 'update', 'delete', 'export'],
        'locations': ['view', 'create', 'update', 'delete'],
        'stock': ['view', 'create', 'adjust', 'transfer'],
        'movements': ['view', 'export'],
    },
    'sales': {
        'dashboard': ['view'],
        'customers': ['view', 'create', 'update', 'delete'],
        'orders': ['view', 'create', 'update', 'delete', 'approve'],
    },
    'quotations': {
        'dashboard': ['view'],
        'quotations': ['view', 'create', 'update', 'delete', 'send', 'approve'],
    },
    'accounting': {
        'dashboard': ['view'],
        'chart_of_accounts': ['view', 'create', 'update', 'delete'],
        'journal_entries': ['view', 'create', 'update', 'delete', 'post'],
        'third_parties': ['view', 'create', 'update', 'delete'],
        'cost_centers': ['view', 'create', 'update', 'delete'],
        'budgets': ['view', 'create', 'update', 'delete'],
        'periods': ['view', 'open', 'close'],
        'policies': ['view', 'update'],
    },
    'admin': {
        'users': ['view', 'create', 'update', 'delete', 'reset_password'],
        'roles': ['view', 'create', 'update', 'delete'],
        'permissions': ['view'],
    },
}
```

### 3. API Endpoints

#### Admin Module (`/api/v1/admin/`)

```
GET    /api/v1/admin/users/              # List users
POST   /api/v1/admin/users/              # Create user
GET    /api/v1/admin/users/{id}/         # Get user details
PUT    /api/v1/admin/users/{id}/         # Update user
DELETE /api/v1/admin/users/{id}/         # Deactivate user
POST   /api/v1/admin/users/{id}/set-role/       # Assign role
POST   /api/v1/admin/users/{id}/reset-password/ # Reset password

GET    /api/v1/admin/roles/              # List roles
POST   /api/v1/admin/roles/              # Create role
GET    /api/v1/admin/roles/{id}/         # Get role details
PUT    /api/v1/admin/roles/{id}/         # Update role
DELETE /api/v1/admin/roles/{id}/         # Delete role (if not system)
POST   /api/v1/admin/roles/{id}/assign-permissions/ # Assign permissions

GET    /api/v1/admin/permissions/        # List all permissions
```

#### User Permissions Endpoint (Updated)

```
GET    /api/v1/me/modules/               # Get user's allowed modules/sections
```

**Response Example**:
```json
{
  "modules": [
    {
      "key": "inventory",
      "name": "Inventario",
      "icon": "pi-box",
      "enabled": true,
      "sections": [
        {
          "key": "dashboard",
          "name": "Dashboard",
          "route": "/inventory/dashboard",
          "enabled": true,
          "actions": ["view"]
        },
        {
          "key": "items",
          "name": "Catálogo",
          "route": "/inventory/items",
          "enabled": true,
          "actions": ["view", "create", "update", "delete"]
        }
      ]
    }
  ]
}
```

### 4. Permission Decorators

```python
# admin_module/permissions.py

class IsAdminModuleAccess(permissions.BasePermission):
    """Only users with admin.users.view permission"""
    def has_permission(self, request, view):
        return has_permission(request.user, 'admin', 'users', 'view')

class HasModulePermission(permissions.BasePermission):
    """Check module-level permission"""
    def __init__(self, module_key, action):
        self.module_key = module_key
        self.action = action
    
    def has_permission(self, request, view):
        return has_permission(request.user, self.module_key, None, self.action)

class HasSectionPermission(permissions.BasePermission):
    """Check section-level permission"""
    def __init__(self, module_key, section_key, action):
        self.module_key = module_key
        self.section_key = section_key
        self.action = action
    
    def has_permission(self, request, view):
        return has_permission(request.user, self.module_key, self.section_key, self.action)
```

### 5. Frontend Architecture

#### New Module Structure
```
frontend/src/app/features/administration/
├── pages/
│   ├── users-list/
│   ├── user-form/
│   ├── roles-list/
│   ├── role-form/
│   └── permissions-list/
├── services/
│   ├── users.service.ts
│   ├── roles.service.ts
│   └── permissions.service.ts
├── models/
│   ├── user.model.ts
│   ├── role.model.ts
│   └── permission.model.ts
└── administration.routes.ts
```

#### Permission Service
```typescript
@Injectable({ providedIn: 'root' })
export class PermissionService {
  private permissions$ = new BehaviorSubject<ModulePermissions[]>([]);
  
  loadPermissions(): Observable<ModulePermissions[]> {
    return this.http.get<{modules: ModulePermissions[]}>('/api/v1/me/modules/')
      .pipe(
        map(response => response.modules),
        tap(modules => this.permissions$.next(modules))
      );
  }
  
  hasPermission(module: string, section?: string, action?: string): boolean {
    // Check cached permissions
  }
  
  canAccessModule(moduleKey: string): boolean {
    // Check if module is enabled for user
  }
}
```

---

## Implementation Plan

### Phase 1: Backend - Models & Migrations (2-3 hours)
1. Create `admin_module` Django app
2. Define models: `Permission`, `Role`, `RolePermission`, `UserRole`
3. Create and run migrations
4. Add model admin interfaces

### Phase 2: Backend - Seed Data (1-2 hours)
1. Create `seed_rbac` management command
2. Define system roles: Admin, Gerencia, Ventas, Inventario, Contabilidad
3. Generate all permissions from `PERMISSION_STRUCTURE`
4. Create demo users with assigned roles
5. Test seed command

### Phase 3: Backend - API Endpoints (3-4 hours)
1. Create serializers for User, Role, Permission
2. Implement ViewSets with proper permissions
3. Add custom actions (set_role, reset_password, assign_permissions)
4. Register routes in `config/urls.py`
5. Test all endpoints with Postman/curl

### Phase 4: Backend - Permission System (2-3 hours)
1. Implement permission decorators
2. Create `has_permission()` utility function
3. Update `/api/v1/me/modules/` endpoint
4. Protect existing endpoints with permissions
5. Write unit tests

### Phase 5: Frontend - Services & Models (2 hours)
1. Generate TypeScript models from OpenAPI
2. Create `PermissionService`
3. Update `AuthService` to load permissions on login
4. Create guards: `AdminGuard`, `PermissionGuard`

### Phase 6: Frontend - Administration Module (4-5 hours)
1. Create module structure and routes
2. Implement Users List (PrimeNG Table)
3. Implement User Form (create/edit)
4. Implement Roles List
5. Implement Role Form with permission assignment
6. Add to main navigation (admin only)

### Phase 7: Frontend - Dynamic UI (2-3 hours)
1. Update Home component to use `/me/modules/`
2. Update Sidebar to show only allowed modules
3. Hide/disable actions based on permissions
4. Test with different user roles

### Phase 8: Testing & QA (2-3 hours)
1. Backend unit tests
2. Manual testing with demo users
3. Security testing (403 responses)
4. UI/UX testing
5. Fix bugs

### Phase 9: Documentation (1-2 hours)
1. Update `ARCHITECTURE.md`
2. Update `openspec/project.md`
3. Create user guide for admin module
4. Document permission structure

**Total Estimated Time**: 19-27 hours

---

## Migration Strategy

### Database Migrations
- New tables: `admin_permission`, `admin_role`, `admin_rolepermission`, `admin_userrole`
- No changes to existing tables
- Seed command can be run multiple times (idempotent)

### Backward Compatibility
- Existing users without roles will have no access (must assign role)
- Superusers bypass all permission checks
- Existing API endpoints remain functional
- Frontend gracefully handles missing permissions

### Rollback Plan
- Database migrations can be reversed
- Feature flag: `ENABLE_RBAC = env.bool('ENABLE_RBAC', default=True)`
- If disabled, all authenticated users have full access

---

## Security Considerations

1. **Permission Checks**: All sensitive endpoints protected
2. **No Client-Side Trust**: Frontend permissions are UX only, backend enforces
3. **Audit Trail**: All role assignments logged with timestamp and assigner
4. **Password Reset**: Secure token-based reset (not implemented in this phase)
5. **Rate Limiting**: Admin endpoints have stricter rate limits

---

## Testing Strategy

### Backend Tests
```python
def test_admin_can_create_user()
def test_non_admin_cannot_access_admin_endpoints()
def test_modules_endpoint_respects_permissions()
def test_role_assignment()
def test_permission_inheritance()
```

### Frontend Tests (Manual)
- Login as `admin_demo` → See all modules
- Login as `ventas_demo` → See only Sales
- Login as `inventario_demo` → See only Inventory
- Login as `contador_demo` → See only Accounting
- Attempt to access `/administracion` as non-admin → 403

---

## Success Criteria

- [ ] Admin can create roles and assign permissions
- [ ] Admin can create users and assign roles
- [ ] User with "Inventario" role only sees Inventory module
- [ ] User with "Contabilidad" role only sees Accounting module
- [ ] Non-admin users get 403 when accessing `/api/v1/admin/`
- [ ] Frontend Home shows only allowed modules
- [ ] Frontend Sidebar shows only allowed sections
- [ ] All changes documented in ARCHITECTURE.md

---

## Future Enhancements

- Object-level permissions (e.g., "can only edit own quotations")
- Permission groups/templates
- Time-based role assignments
- Permission delegation
- Audit log UI
- Role hierarchy (inheritance)

---

## Dependencies

- Django REST Framework
- PrimeNG (already installed)
- No new external dependencies required

---

## Risks & Mitigation

| Risk | Impact | Mitigation |
|------|--------|------------|
| Breaking existing auth | High | Comprehensive testing, feature flag |
| Performance degradation | Medium | Cache permissions in memory, optimize queries |
| Complex permission logic | Medium | Clear documentation, unit tests |
| User lockout | High | Superuser bypass, seed command creates admin |

---

## Approval

- [ ] Technical Lead Review
- [ ] Security Review
- [ ] Product Owner Approval

---

## Related Documents

- `ARCHITECTURE.md` - System architecture
- `openspec/project.md` - Project conventions
- `docs/adr/` - Architecture decisions
