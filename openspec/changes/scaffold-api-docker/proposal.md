# Scaffold API Layer & Docker

This proposal focuses on exposing the Core Business Logic via a robust, documented REST API and containerizing the application for portable development and deployment.

## Motivation
Currently, the system is only accessible via the Django Admin and Python Shell. To enable the Angular Frontend development and ensure consistent deployment across environments, we need a standard API layer and Docker support.

## Goals
1.  **Expose Business Logic**: Create RESTful endpoints for Inventory (Transactions, Stock) and Quotations (Lifecycle).
2.  **Document Interface**: Auto-generate OpenAPI (Swagger) documentation using `drf-spectacular`.
3.  **Containerize Application**: Create a production-ready `Dockerfile` and a developer-friendly `docker-compose.yml`.

## Scope
-   **API**: `InventoryViewSet`, `QuotationViewSet`.
-   **Docs**: Swagger UI at `/api/schema/swagger-ui/`.
-   **Infrastructure**: `Dockerfile`, `docker-compose.yml` (App + DB + Redis placeholder).
