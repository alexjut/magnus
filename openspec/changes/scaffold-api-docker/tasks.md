# Tasks

1.  **Docker Infrastructure**
    -   [ ] Create `Dockerfile` optimized for Python/Django.
    -   [ ] Create `docker-compose.yml` with Postgres and Redis services.
    -   [ ] Add `.dockerignore` to exclude venv and artifacts.

2.  **API Configuration**
    -   [ ] Install and configure `drf-spectacular` in `settings.py`.
    -   [ ] Configure DRF `DEFAULT_SCHEMA_CLASS`.
    -   [ ] Register schema URLs (`/api/schema/`, `/api/schema/swagger-ui/`).

3.  **Inventory API**
    -   [ ] Create `inventory/serializers.py` (Location, Transaction, Ledger).
    -   [ ] Implement `InventoryViewSet` in `inventory/views.py`.
    -   [ ] Register sub-router in `inventory/urls.py`.

4.  **Quotations API**
    -   [ ] Create `quotations/serializers.py`.
    -   [ ] Implement `QuotationViewSet` with `@action` for FSM transitions.
    -   [ ] Register sub-router in `quotations/urls.py`.

5.  **Main Router**
    -   [ ] Aggregate app routers in `config/api_router.py`.
    -   [ ] Include API router in `config/urls.py` under `/api/v1/`.
