# Specification: Authentication & Security

## 1. Authentication
### 1.1 Login
*   **MUST** validate credentials against Django User database.
*   **MUST** return `access` (short-lived) and `refresh` (long-lived) tokens (RFC 7519).
*   **MUST** fail with 401 Unauthorized for invalid credentials.

### 1.2 Session Management
*   Frontend **MUST** store tokens securely.
*   Frontend **MUST** automatically refresh access tokens when expired.
*   Logout **MUST** invalidate tokens on the client side (and blocklist on server if enabled).

## 2. Password Management
### 2.1 Reset via Email
*   Users **MUST** be able to request a password reset via email.
*   The email **MUST** contain a link to the Frontend route `/reset-password/<uid>/<token>`.
*   The reset link **MUST** allow setting a new password.

## 3. Authorization (RBAC)
### 3.1 Roles
Defined system roles:
*   **Admin**: Full access to all modules.
*   **Manager**: Can Create/Edit Locations, Quotations, and view Ledgers.
*   **Viewer**: Read-only access to specific lists.

### 3.2 Route Protection
*   All `/api/*` endpoints except `/auth/*` **MUST** require authentication.
*   Angular Routes `/inventory/*` **MUST** be protected by `AuthGuard`.

## 4. User Interface (Premium Standard)
### 4.1 Login Screen
*   **MUST** feature a visually striking background (e.g., abstract 3D shape or gradient).
*   **MUST** use a "Glassmorphism" card for the form (`backdrop-filter`).
*   **MUST** provide visual feedback (spinners, snackbars) for loading/error states.

### 4.2 Transitions
*   Route changes **SHOULD** have smooth fade/slide animations.
*   Buttons **should** have active states and hover elevation.
