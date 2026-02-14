# OpenSpec Proposal: Implement Advanced Authentication System

## 1. Motivation
The current platform lacks a secure authentication mechanism, limiting it to development environments. To move towards a production-grade ERP, we need a robust system that handles secure login, role-based access control (RBAC), and user management features like password resets via email. Additionally, the frontend needs to be elevated to a "premium" visual standard using SASS and modern design patterns to match the "Best-in-Class" backend architecture.

## 2. Goals
*   **Secure Authentication**: Implement JWT-based authentication using `dj-rest-auth` and `simplejwt`.
*   **Role-Based Access Control (RBAC)**: Enforce permissions using Django Groups and granular Angular Route Guards.
*   **User Management**: Support secure registration, password changes, and e-mail based password resets.
*   **Premium UI/UX**: Overhaul the frontend styling architecture to use SASS (SCSS), supporting themes, glassmorphism, and responsive design.
*   **Developer Experience**: maintain strict type safety in Angular and clean separation of concerns in Django.

## 3. Scope
### Backend (Django)
*   Install and configure `dj-rest-auth`, `django-allauth`, and `djangorestframework-simplejwt`.
*   Configure SMTP backend (console for dev, ready for SMTP in prod) for email sending.
*   Define initial User Roles (e.g., `Admin`, `Inventory Manager`, `Sales`).
*   Update API schema to include auth endpoints.

### Frontend (Angular)
*   Migrate CSS to SASS (SCSS).
*   Implement `AuthService`, `AuthGuard`, and `AuthInterceptor`.
*   Create a dedicated `AuthLayout` for login/register pages.
*   Develop "Premium" UI components for Login, Registration, and Password Reset.
*   Integrate User Menu in the Main Layout with Logout functionality.

## 4. Risks & Mitigations
*   **Breaking Changes**: Switching from CSS to SASS requires updating `angular.json` and checking existing styles. *Mitigation: We will perform the migration atomically and test the build.*
*   **Complexity**: `django-allauth` can be complex to configure. *Mitigation: We will stick to the headless configuration suited for SPA APIs.*
