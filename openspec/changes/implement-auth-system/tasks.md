# Tasks: Implement Auth System

## Backend Implementation
- [ ] Install dependencies: `dj-rest-auth`, `django-allauth`, `djangorestframework-simplejwt` <!-- id: 1 -->
- [ ] Update `settings.py` (INSTALLED_APPS, REST_FRAMEWORK defaults, JWT settings) <!-- id: 2 -->
- [ ] Configure `django-allauth` (headless mode, email backend) <!-- id: 3 -->
- [ ] Add URLs to `config/api_router.py` or separate `auth_urls.py` <!-- id: 4 -->
- [ ] Run migrations <!-- id: 5 -->
- [ ] Create initial Groups (Roles) via Data Migration/Script <!-- id: 6 -->

## Frontend Architecture (SASS & Config)
- [ ] Update Angular config to generic SCSS <!-- id: 7 -->
- [ ] Create SASS architecture (`styles/variables.scss`, `styles/mixins.scss`, `styles/theme.scss`) <!-- id: 8 -->
- [ ] Create `AuthLayoutComponent` (simple layout for auth pages) <!-- id: 9 -->

## Frontend Logic
- [ ] Generate API Client (to pick up new auth endpoints) or create manual AuthService if generator struggles with generic auth libs <!-- id: 10 -->
- [ ] Implement `AuthService` (login, logout, token storage) <!-- id: 11 -->
- [ ] Implement `AuthInterceptor` (attach token to headers) <!-- id: 12 -->
- [ ] Implement `AuthGuard` (protect routes) <!-- id: 13 -->

## Frontend UI (Premium)
- [ ] Implement `LoginComponent` (Glassmorphism design) <!-- id: 14 -->
- [ ] Implement `RegisterComponent` <!-- id: 15 -->
- [ ] Implement `RequestPasswordResetComponent` <!-- id: 16 -->
- [ ] Implement `PasswordResetConfirmComponent` <!-- id: 17 -->
- [ ] Update `MainLayoutComponent` to include User Menu (Avatar + Logout) <!-- id: 18 -->

## Verification
- [ ] Verify Login flow (Success/Failure) <!-- id: 19 -->
- [ ] Verify Password Reset flow (Email link -> New Password) <!-- id: 20 -->
- [ ] Verify Protected Routes (Redirect to login if unauth) <!-- id: 21 -->
