# Design Document: RBAC System

## Architecture Overview

### System Components

```mermaid
graph TD
    A[User] -->|Assigned| B[UserRole]
    B -->|References| C[Role]
    C -->|Has Many| D[RolePermission]
    D -->|References| E[Permission]
    E -->|Defines| F[Module.Section.Action]
    
    G[API Request] -->|Check| H[Permission Decorator]
    H -->|Query| B
    H -->|Validate| E
    H -->|Allow/Deny| I[ViewSet]
```

### Permission Model

Permissions follow a hierarchical structure:

```
{module_key}.{section_key}.{action}
```

Examples:
- `inventory.items.create` - Can create inventory items
- `accounting.journal_entries.post` - Can post journal entries
- `admin.users.view` - Can view user list

### Data Flow

#### 1. User Login
```
User Login → JWT Token → Load Permissions → Cache in Frontend
```

#### 2. Permission Check (Backend)
```
API Request → Extract Token → Get User → Get UserRoles → Get Permissions → Validate → Allow/Deny
```

#### 3. Dynamic UI Rendering (Frontend)
```
App Init → Call /me/modules/ → Parse Permissions → Update Navigation → Show/Hide Components
```

## Database Schema

```sql
-- Permissions table
CREATE TABLE admin_permission (
    id SERIAL PRIMARY KEY,
    module_key VARCHAR(50) NOT NULL,
    section_key VARCHAR(50),
    action VARCHAR(20) NOT NULL,
    code VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Roles table
CREATE TABLE admin_role (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    is_system_role BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_by_id INTEGER REFERENCES auth_user(id)
);

-- Role-Permission relationship
CREATE TABLE admin_rolepermission (
    id SERIAL PRIMARY KEY,
    role_id INTEGER REFERENCES admin_role(id) ON DELETE CASCADE,
    permission_id INTEGER REFERENCES admin_permission(id) ON DELETE CASCADE,
    granted_at TIMESTAMP DEFAULT NOW(),
    granted_by_id INTEGER REFERENCES auth_user(id),
    UNIQUE(role_id, permission_id)
);

-- User-Role relationship
CREATE TABLE admin_userrole (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES auth_user(id) ON DELETE CASCADE,
    role_id INTEGER REFERENCES admin_role(id) ON DELETE CASCADE,
    assigned_at TIMESTAMP DEFAULT NOW(),
    assigned_by_id INTEGER REFERENCES auth_user(id),
    is_active BOOLEAN DEFAULT TRUE,
    UNIQUE(user_id, role_id)
);

-- Indexes for performance
CREATE INDEX idx_permission_code ON admin_permission(code);
CREATE INDEX idx_userrole_user ON admin_userrole(user_id) WHERE is_active = TRUE;
CREATE INDEX idx_rolepermission_role ON admin_rolepermission(role_id);
```

## API Design

### Response Format

All endpoints follow consistent response format:

**Success Response**:
```json
{
  "data": { ... },
  "meta": {
    "timestamp": "2026-01-07T12:00:00Z"
  }
}
```

**Error Response** (RFC 7807):
```json
{
  "type": "https://api.magnus-erp.com/errors/permission-denied",
  "title": "Permission Denied",
  "status": 403,
  "detail": "You do not have permission to access this resource",
  "instance": "/api/v1/admin/users/"
}
```

### Pagination

List endpoints use cursor-based pagination:

```json
{
  "data": [...],
  "meta": {
    "count": 50,
    "next": "https://api.../users/?cursor=xyz",
    "previous": null
  }
}
```

## Security Model

### Permission Hierarchy

1. **Superuser**: Bypasses all checks (Django's `is_superuser`)
2. **Admin Role**: Has `admin.*.*` permissions
3. **Custom Roles**: Specific permissions only

### Permission Evaluation

```python
def has_permission(user, module_key, section_key=None, action='view'):
    # 1. Check if superuser
    if user.is_superuser:
        return True
    
    # 2. Get active user roles
    user_roles = UserRole.objects.filter(
        user=user,
        is_active=True
    ).select_related('role')
    
    # 3. Build permission code
    if section_key:
        code = f"{module_key}.{section_key}.{action}"
    else:
        code = f"{module_key}.*.{action}"
    
    # 4. Check if any role has permission
    return Permission.objects.filter(
        code=code,
        rolepermission__role__in=[ur.role for ur in user_roles]
    ).exists()
```

### Rate Limiting

Admin endpoints have stricter rate limits:

```python
# settings.py
REST_FRAMEWORK = {
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/hour',
        'user': '1000/hour',
        'admin': '500/hour',  # Stricter for admin operations
    }
}
```

## Frontend Architecture

### State Management

```typescript
// Permission state
interface PermissionState {
  modules: ModulePermission[];
  loaded: boolean;
  loading: boolean;
  error: string | null;
}

// Module permission structure
interface ModulePermission {
  key: string;
  name: string;
  icon: string;
  enabled: boolean;
  sections: SectionPermission[];
}

interface SectionPermission {
  key: string;
  name: string;
  route: string;
  enabled: boolean;
  actions: string[];  // ['view', 'create', 'update', 'delete']
}
```

### Permission Service

```typescript
@Injectable({ providedIn: 'root' })
export class PermissionService {
  private permissionsSubject = new BehaviorSubject<ModulePermission[]>([]);
  public permissions$ = this.permissionsSubject.asObservable();
  
  constructor(private http: HttpClient) {}
  
  loadPermissions(): Observable<ModulePermission[]> {
    return this.http.get<{modules: ModulePermission[]}>('/api/v1/me/modules/')
      .pipe(
        map(response => response.modules),
        tap(modules => {
          this.permissionsSubject.next(modules);
          localStorage.setItem('permissions', JSON.stringify(modules));
        }),
        catchError(error => {
          console.error('Failed to load permissions', error);
          return of([]);
        })
      );
  }
  
  hasPermission(module: string, section?: string, action: string = 'view'): boolean {
    const modules = this.permissionsSubject.value;
    const mod = modules.find(m => m.key === module);
    
    if (!mod || !mod.enabled) return false;
    
    if (!section) return true;
    
    const sec = mod.sections.find(s => s.key === section);
    return sec?.enabled && sec.actions.includes(action);
  }
  
  canAccessModule(moduleKey: string): boolean {
    const modules = this.permissionsSubject.value;
    return modules.some(m => m.key === moduleKey && m.enabled);
  }
}
```

### Guards

```typescript
@Injectable({ providedIn: 'root' })
export class AdminGuard implements CanActivate {
  constructor(private permissionService: PermissionService, private router: Router) {}
  
  canActivate(): boolean {
    if (this.permissionService.canAccessModule('admin')) {
      return true;
    }
    this.router.navigate(['/']);
    return false;
  }
}

@Injectable({ providedIn: 'root' })
export class PermissionGuard implements CanActivate {
  constructor(private permissionService: PermissionService, private router: Router) {}
  
  canActivate(route: ActivatedRouteSnapshot): boolean {
    const module = route.data['module'];
    const section = route.data['section'];
    const action = route.data['action'] || 'view';
    
    if (this.permissionService.hasPermission(module, section, action)) {
      return true;
    }
    
    this.router.navigate(['/']);
    return false;
  }
}
```

## Performance Considerations

### Backend Optimization

1. **Query Optimization**:
   - Use `select_related()` for user roles
   - Use `prefetch_related()` for permissions
   - Cache permission checks in request context

2. **Caching Strategy**:
   ```python
   # Cache user permissions for 5 minutes
   @cache_memoize(timeout=300, cache_key_prefix='user_perms')
   def get_user_permissions(user_id):
       return list(Permission.objects.filter(
           rolepermission__role__userrole__user_id=user_id,
           rolepermission__role__userrole__is_active=True
       ).values_list('code', flat=True))
   ```

3. **Database Indexes**:
   - Index on `UserRole.user_id` + `is_active`
   - Index on `Permission.code`
   - Composite index on `RolePermission(role_id, permission_id)`

### Frontend Optimization

1. **Lazy Loading**: Admin module loaded only when accessed
2. **Permission Caching**: Store in localStorage, refresh on login
3. **Reactive Updates**: Use RxJS for efficient state management

## Testing Strategy

### Unit Tests (Backend)

```python
# Test permission model
def test_permission_code_generation()
def test_role_permission_assignment()
def test_user_role_assignment()

# Test permission checks
def test_superuser_bypasses_all_checks()
def test_user_with_permission_allowed()
def test_user_without_permission_denied()
def test_inactive_role_ignored()

# Test API endpoints
def test_admin_can_list_users()
def test_non_admin_cannot_list_users()
def test_create_role_with_permissions()
def test_assign_role_to_user()
```

### Integration Tests

```python
def test_full_rbac_flow():
    # 1. Create role with specific permissions
    # 2. Assign role to user
    # 3. Login as user
    # 4. Verify /me/modules/ returns correct data
    # 5. Attempt to access allowed endpoint → 200
    # 6. Attempt to access forbidden endpoint → 403
```

### Frontend Tests (Manual)

- [ ] Login as each demo user
- [ ] Verify correct modules shown in Home
- [ ] Verify correct sections shown in Sidebar
- [ ] Verify actions (buttons) shown/hidden correctly
- [ ] Attempt to access forbidden routes → redirect
- [ ] Verify admin module accessible only to admin

## Migration Path

### Phase 1: Deploy Backend
1. Run migrations
2. Run `seed_rbac` command
3. Assign admin role to existing users
4. Deploy to staging
5. Test with demo users

### Phase 2: Deploy Frontend
1. Deploy new Angular build
2. Clear user caches
3. Users re-login to get new permissions
4. Monitor for errors

### Phase 3: Cleanup
1. Remove any hardcoded permission checks
2. Update documentation
3. Train users on new admin module

## Monitoring & Observability

### Metrics to Track

1. **Permission Check Performance**: Average time for permission validation
2. **Failed Permission Checks**: Count of 403 responses
3. **Role Assignments**: Track who assigns what roles
4. **Admin Module Usage**: Track admin operations

### Logging

```python
# Log all admin operations
logger.info(
    "Role assigned",
    extra={
        "user_id": user.id,
        "role_id": role.id,
        "assigned_by": request.user.id,
        "timestamp": timezone.now()
    }
)
```

## Future Enhancements

1. **Object-Level Permissions**: "Can only edit own quotations"
2. **Time-Based Roles**: Temporary access grants
3. **Permission Delegation**: Users can delegate their permissions
4. **Audit Log UI**: View all permission changes
5. **Role Templates**: Pre-configured role sets
6. **Permission Groups**: Logical grouping of permissions
