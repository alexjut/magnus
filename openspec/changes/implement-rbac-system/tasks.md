# Implementation Tasks: RBAC System

## Phase 1: Backend - Models & Database

### Task 1.1: Create Django App
- [ ] Create `admin_module` app: `python manage.py startapp admin_module`
- [ ] Add to `INSTALLED_APPS` in `config/settings.py`
- [ ] Create `admin_module/apps.py` configuration

**Estimated Time**: 15 minutes

---

### Task 1.2: Define Models
- [ ] Create `Permission` model in `admin_module/models.py`
- [ ] Create `Role` model
- [ ] Create `RolePermission` model (M2M through table)
- [ ] Create `UserRole` model (M2M through table)
- [ ] Add `__str__` methods and Meta classes
- [ ] Add model documentation

**Files**:
- `admin_module/models.py`

**Estimated Time**: 1 hour

---

### Task 1.3: Create Migrations
- [ ] Run `python manage.py makemigrations admin_module`
- [ ] Review migration file
- [ ] Run `python manage.py migrate`
- [ ] Verify tables created in database

**Estimated Time**: 15 minutes

---

### Task 1.4: Register Models in Admin
- [ ] Create `admin_module/admin.py`
- [ ] Register `Permission`, `Role`, `RolePermission`, `UserRole`
- [ ] Add list_display, search_fields, filters
- [ ] Test in Django admin

**Estimated Time**: 30 minutes

---

## Phase 2: Backend - Seed Data

### Task 2.1: Create Seed Command
- [ ] Create `admin_module/management/commands/seed_rbac.py`
- [ ] Implement `handle()` method
- [ ] Add command help text

**Estimated Time**: 15 minutes

---

### Task 2.2: Define Permission Structure
- [ ] Create `PERMISSION_STRUCTURE` dict in command
- [ ] Define all modules: inventory, sales, quotations, accounting, admin
- [ ] Define sections for each module
- [ ] Define actions for each section

**Estimated Time**: 30 minutes

---

### Task 2.3: Generate Permissions
- [ ] Loop through `PERMISSION_STRUCTURE`
- [ ] Create `Permission` objects
- [ ] Use `get_or_create()` for idempotency
- [ ] Log created permissions

**Estimated Time**: 30 minutes

---

### Task 2.4: Create System Roles
- [ ] Create "Admin" role with all permissions
- [ ] Create "Gerencia" role with view-all permissions
- [ ] Create "Ventas" role with sales permissions
- [ ] Create "Inventario" role with inventory permissions
- [ ] Create "Contabilidad" role with accounting permissions
- [ ] Mark as `is_system_role=True`

**Estimated Time**: 45 minutes

---

### Task 2.5: Create Demo Users
- [ ] Create `admin_demo` user with Admin role
- [ ] Create `ventas_demo` user with Ventas role
- [ ] Create `inventario_demo` user with Inventario role
- [ ] Create `contador_demo` user with Contabilidad role
- [ ] Set passwords (use `make_password()`)
- [ ] Assign roles via `UserRole`

**Estimated Time**: 30 minutes

---

### Task 2.6: Test Seed Command
- [ ] Run `python manage.py seed_rbac`
- [ ] Verify all permissions created
- [ ] Verify all roles created
- [ ] Verify all users created
- [ ] Test idempotency (run again, no duplicates)

**Estimated Time**: 15 minutes

---

## Phase 3: Backend - API Endpoints

### Task 3.1: Create Serializers
- [ ] Create `admin_module/serializers.py`
- [ ] `PermissionSerializer`
- [ ] `RoleSerializer` (with nested permissions)
- [ ] `RolePermissionSerializer`
- [ ] `UserSerializer` (with roles)
- [ ] `UserRoleSerializer`
- [ ] Add validation logic

**Estimated Time**: 1.5 hours

---

### Task 3.2: Create ViewSets
- [ ] Create `admin_module/views.py`
- [ ] `PermissionViewSet` (read-only)
- [ ] `RoleViewSet` (CRUD)
- [ ] `UserViewSet` (CRUD)
- [ ] Add pagination, filtering, search
- [ ] Add permission classes

**Estimated Time**: 2 hours

---

### Task 3.3: Add Custom Actions
- [ ] `UserViewSet.set_role()` - POST `/users/{id}/set-role/`
- [ ] `UserViewSet.reset_password()` - POST `/users/{id}/reset-password/`
- [ ] `RoleViewSet.assign_permissions()` - POST `/roles/{id}/assign-permissions/`
- [ ] Add request/response serializers
- [ ] Add validation

**Estimated Time**: 1 hour

---

### Task 3.4: Register Routes
- [ ] Create `admin_module/urls.py`
- [ ] Register router with ViewSets
- [ ] Include in `config/urls.py` as `/api/v1/admin/`
- [ ] Test routes with `python manage.py show_urls`

**Estimated Time**: 15 minutes

---

### Task 3.5: Test Endpoints
- [ ] Test GET `/api/v1/admin/users/`
- [ ] Test POST `/api/v1/admin/users/`
- [ ] Test GET `/api/v1/admin/roles/`
- [ ] Test POST `/api/v1/admin/roles/`
- [ ] Test POST `/api/v1/admin/users/{id}/set-role/`
- [ ] Verify responses match schema

**Estimated Time**: 1 hour

---

## Phase 4: Backend - Permission System

### Task 4.1: Create Permission Utilities
- [ ] Create `admin_module/permissions.py`
- [ ] Implement `has_permission(user, module, section, action)` function
- [ ] Add caching with `@cache_memoize`
- [ ] Add logging for permission checks

**Estimated Time**: 45 minutes

---

### Task 4.2: Create Permission Classes
- [ ] `IsAdminModuleAccess` - requires admin.users.view
- [ ] `HasModulePermission(module, action)` - generic module check
- [ ] `HasSectionPermission(module, section, action)` - specific section check
- [ ] Add to `admin_module/permissions.py`

**Estimated Time**: 1 hour

---

### Task 4.3: Protect Admin Endpoints
- [ ] Add `IsAdminModuleAccess` to all admin ViewSets
- [ ] Test non-admin user gets 403
- [ ] Test admin user gets 200

**Estimated Time**: 30 minutes

---

### Task 4.4: Update /me/modules/ Endpoint
- [ ] Update `core/views.py` (or create if doesn't exist)
- [ ] Implement `MeModulesView`
- [ ] Query user permissions
- [ ] Build module/section structure
- [ ] Return JSON with enabled modules
- [ ] Add to `core/urls.py`

**Estimated Time**: 1.5 hours

---

### Task 4.5: Write Permission Tests
- [ ] Test `has_permission()` function
- [ ] Test superuser bypass
- [ ] Test user with permission
- [ ] Test user without permission
- [ ] Test inactive role ignored
- [ ] Test `/me/modules/` response

**Estimated Time**: 1 hour

---

## Phase 5: Frontend - Services & Models

### Task 5.1: Generate TypeScript Models
- [ ] Run OpenAPI generator (if available)
- [ ] Or manually create interfaces in `src/app/core/models/`
- [ ] `user.model.ts`
- [ ] `role.model.ts`
- [ ] `permission.model.ts`
- [ ] `module-permission.model.ts`

**Estimated Time**: 45 minutes

---

### Task 5.2: Create Permission Service
- [ ] Create `src/app/core/services/permission.service.ts`
- [ ] Implement `loadPermissions()` method
- [ ] Implement `hasPermission()` method
- [ ] Implement `canAccessModule()` method
- [ ] Add caching logic
- [ ] Integrate with `AuthService`

**Estimated Time**: 1 hour

---

### Task 5.3: Create Guards
- [ ] Create `src/app/core/guards/admin.guard.ts`
- [ ] Create `src/app/core/guards/permission.guard.ts`
- [ ] Implement `canActivate()` logic
- [ ] Add redirect on failure

**Estimated Time**: 30 minutes

---

### Task 5.4: Update Auth Service
- [ ] Update `AuthService.login()` to call `loadPermissions()`
- [ ] Store permissions in service
- [ ] Clear permissions on logout

**Estimated Time**: 30 minutes

---

## Phase 6: Frontend - Administration Module

### Task 6.1: Create Module Structure
- [ ] Create `src/app/features/administration/` folder
- [ ] Create `administration.routes.ts`
- [ ] Create `pages/` folder
- [ ] Create `services/` folder
- [ ] Create `models/` folder

**Estimated Time**: 15 minutes

---

### Task 6.2: Create API Services
- [ ] Create `services/users.service.ts`
- [ ] Create `services/roles.service.ts`
- [ ] Create `services/permissions.service.ts`
- [ ] Implement CRUD methods
- [ ] Add error handling

**Estimated Time**: 1 hour

---

### Task 6.3: Users List Component
- [ ] Create `pages/users-list/users-list.component.ts`
- [ ] Add PrimeNG Table with pagination
- [ ] Add search/filter functionality
- [ ] Add "Create User" button
- [ ] Add edit/delete actions
- [ ] Style with PrimeNG theme

**Estimated Time**: 2 hours

---

### Task 6.4: User Form Component
- [ ] Create `pages/user-form/user-form.component.ts`
- [ ] Create reactive form with validation
- [ ] Add role assignment dropdown
- [ ] Add save/cancel buttons
- [ ] Handle create and edit modes
- [ ] Add error messages

**Estimated Time**: 1.5 hours

---

### Task 6.5: Roles List Component
- [ ] Create `pages/roles-list/roles-list.component.ts`
- [ ] Add PrimeNG Table
- [ ] Add "Create Role" button
- [ ] Add edit/delete actions
- [ ] Show permission count

**Estimated Time**: 1.5 hours

---

### Task 6.6: Role Form Component
- [ ] Create `pages/role-form/role-form.component.ts`
- [ ] Create form with name/description
- [ ] Add permission assignment (multi-select or tree)
- [ ] Group permissions by module
- [ ] Add save/cancel buttons

**Estimated Time**: 2 hours

---

### Task 6.7: Add to Navigation
- [ ] Update main navigation to include "Administración"
- [ ] Show only if user has admin permissions
- [ ] Add icon and route

**Estimated Time**: 15 minutes

---

## Phase 7: Frontend - Dynamic UI

### Task 7.1: Update Home Component
- [ ] Modify `home-dashboard.component.ts`
- [ ] Call `PermissionService.permissions$`
- [ ] Render cards dynamically from API
- [ ] Hide disabled modules
- [ ] Update styling

**Estimated Time**: 1 hour

---

### Task 7.2: Update Sidebar Component
- [ ] Modify `main-layout.component.ts` (or sidebar component)
- [ ] Subscribe to `PermissionService.permissions$`
- [ ] Render menu items dynamically
- [ ] Hide disabled sections
- [ ] Update icons and labels

**Estimated Time**: 1.5 hours

---

### Task 7.3: Add Action-Level Permissions
- [ ] Create directive `*hasPermission="'module.section.action'"`
- [ ] Use to show/hide buttons (Create, Edit, Delete)
- [ ] Apply to all existing components

**Estimated Time**: 1 hour

---

## Phase 8: Testing & QA

### Task 8.1: Backend Unit Tests
- [ ] Write tests in `admin_module/tests/`
- [ ] Test models
- [ ] Test serializers
- [ ] Test views
- [ ] Test permissions
- [ ] Run with `pytest`

**Estimated Time**: 2 hours

---

### Task 8.2: Manual Frontend Testing
- [ ] Login as `admin_demo` - verify sees all modules
- [ ] Login as `ventas_demo` - verify sees only Sales
- [ ] Login as `inventario_demo` - verify sees only Inventory
- [ ] Login as `contador_demo` - verify sees only Accounting
- [ ] Test creating users/roles as admin
- [ ] Test accessing `/administracion` as non-admin → redirect

**Estimated Time**: 1.5 hours

---

### Task 8.3: Security Testing
- [ ] Attempt to call admin endpoints without token → 401
- [ ] Attempt to call admin endpoints as non-admin → 403
- [ ] Verify frontend hides admin module for non-admin
- [ ] Verify backend blocks forbidden actions

**Estimated Time**: 1 hour

---

### Task 8.4: Bug Fixes
- [ ] Fix any issues found during testing
- [ ] Update tests
- [ ] Re-test

**Estimated Time**: 2 hours (buffer)

---

## Phase 9: Documentation

### Task 9.1: Update ARCHITECTURE.md
- [ ] Add RBAC section
- [ ] Document permission structure
- [ ] Add diagrams
- [ ] Explain how to extend

**Estimated Time**: 1 hour

---

### Task 9.2: Update openspec/project.md
- [ ] Add admin module routes
- [ ] Document API endpoints
- [ ] Add conventions for permissions

**Estimated Time**: 30 minutes

---

### Task 9.3: Create User Guide
- [ ] Create `docs/admin-module-guide.md`
- [ ] How to create roles
- [ ] How to assign permissions
- [ ] How to manage users
- [ ] Screenshots

**Estimated Time**: 1 hour

---

### Task 9.4: Update README
- [ ] Add section on RBAC
- [ ] Document demo users
- [ ] Add seed command instructions

**Estimated Time**: 15 minutes

---

## Total Estimated Time: 32-38 hours

## Commit Strategy

Each phase should be a separate commit:

1. `feat(admin): create admin_module app and models`
2. `feat(admin): add seed_rbac command with demo data`
3. `feat(admin): implement admin API endpoints`
4. `feat(admin): add permission system and decorators`
5. `feat(admin): update /me/modules/ endpoint`
6. `feat(frontend): add permission service and guards`
7. `feat(frontend): create administration module UI`
8. `feat(frontend): implement dynamic navigation`
9. `test(admin): add comprehensive test suite`
10. `docs: update architecture and user guides`
