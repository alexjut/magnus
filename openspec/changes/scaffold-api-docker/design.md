# API & Docker Design

## API Architecture
We will use **Django REST Framework (DRF)** with **ViewSets** and **Routers** for standard CRUD operations, and custom Actions for FSM transitions.

### Endpoints Structure
-   `/api/v1/inventory/locations/` (manage warehouses)
-   `/api/v1/inventory/transactions/` (audit ledger)
-   `/api/v1/quotations/` (manage quotations)
    -   `POST /api/v1/quotations/{id}/send/` (Trigger transition)
    -   `POST /api/v1/quotations/{id}/accept/` (Trigger transition)

### Documentation
`drf-spectacular` will be configured to:
-   Generate `schema.yml`.
-   Serve Swagger UI at `/api/schema/swagger-ui/`.
-   Serve Redoc at `/api/schema/redoc/`.

## Containerization Strategy
### Dockerfile
-   **Base Image**: `python:3.12-slim` for size and security.
-   **User**: Non-root user `app` for security.
-   **Multi-stage**: Not strictly necessary for Python, but used to separate build deps.

### Docker Compose
-   **Services**:
    -   `web`: The Django app (gunicorn/uvicorn or runserver).
    -   `db`: PostgreSQL 16.
    -   `redis`: Redis 7 (for future caching/Celery).
