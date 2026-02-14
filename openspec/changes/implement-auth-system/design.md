# design.md

## Architecture

### 1. Authentication Flow (JWT)
We will use **JSON Web Tokens (JWT)** for stateless authentication.
1.  **Login**: Frontend sends `username/password` -> Backend (`/dj-rest-auth/login/`) -> Returns `access_token` & `refresh_token`.
2.  **Storage**: Tokens stored in secure storage (HttpOnly cookies preferred for production, but `localStorage` acceptable for this stage for simplicity if configured securely). *Decision: Use localStorage for Access Token, HttpOnly Cookie for Refresh Token ideally, but standard simplejwt setup often uses JSON bodies. We will start with JSON body response for ease of integration with generated API client.*
3.  **Requests**: Angular `AuthInterceptor` attaches `Authorization: Bearer <token>` to every API request.
4.  **Refresh**: `AuthInterceptor` handles 401 errors by attempting to refresh the token transparently.

### 2. Role-Based Access Control (RBAC)
*   **Backend**: Django `Groups` will act as Roles. Permissions will be assigned to Groups.
*   **Frontend**: User profile endpoint returns `groups` or `roles`. `RoleGuard` checks these against route data (e.g., `canActivate: [RoleGuard], data: { roles: ['Manager'] }`).

### 3. Password Reset Flow
1.  User requests reset with Email.
2.  Backend generates token and sends link (to frontend URL) via Email.
3.  User clicks link -> Frontend `PasswordResetConfirmComponent`.
4.  Frontend posts `token` + `new_password` to Backend.

### 4. Frontend Styling Architecture (SASS)
We will switch to SCSS and adopt a **Variables & Mixins** pattern:
*   `src/styles/variables.scss`: Colors, Fonts, Breakpoints.
*   `src/styles/mixins.scss`: Flexbox utils, Glassmorphism, Shadows.
*   `src/styles/theme.scss`: Global theme definitions.
*   **Visual Style**:
    *   **Glassmorphism**: Translucent cards with blurred backgrounds (`backdrop-filter: blur`).
    *   **Vibrant Gradients**: Backgrounds using mesh gradients.
    *   **Micro-interactions**: Hover effects on inputs and buttons using CSS transitions.

## Data Models (Backend)
No new models required. We leverage `django.contrib.auth.models.User` and `django.contrib.auth.models.Group`.

## API Interface
New endpoints provided by `dj-rest-auth`:
*   `POST /api/auth/login/`
*   `POST /api/auth/logout/`
*   `POST /api/auth/password/reset/`
*   `POST /api/auth/password/reset/confirm/`
*   `POST /api/auth/token/refresh/`
*   `GET /api/auth/user/` (User details)
