# Change: Enable API CORS Support

## Why
The Angular frontend runs on a different specific port/origin (e.g., `http://localhost:4200` or `http://localhost`) than the Django API (`http://localhost:8001`). Browsers block these requests by default due to Same-Origin Policy. To allow the frontend to consume the API, we must strictly enable Cross-Origin Resource Sharing (CORS). Additionally, `ALLOWED_HOSTS` must accept the container hostnames in Docker.

## What Changes
- Install and configure `django-cors-headers`.
- Enable CORS middleware in Django settings.
- Configure `ALLOWED_HOSTS` to be dynamic via environment variables, supporting Docker service names.
- Allow all origins (`CORS_ALLOW_ALL_ORIGINS = True`) for the development phase (scoped to this change, might be tightened later).

## Impact
- **Affected Specs**: `api-security`
- **Affected Code**: `config/settings.py`
