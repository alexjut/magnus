# Tasks

1.  **Project Initialization**
    -   [ ] Run `ng new antigravity-web --standalone --routing --style=css`.
    -   [ ] Add `openapi-generator-cli` dev dependency.
    -   [ ] Configure proxy.conf.json to forward `/api` to Django.

2.  **API Client Generation**
    -   [ ] Download `schema.yml` from running backend.
    -   [ ] Generate Angular services using `openapi-generator`.
    -   [ ] Configure `ApiModule` in `app.config.ts`.

3.  **Layout & Routing**
    -   [ ] Create `MainLayoutComponent` (Sidebar + RouterOutlet).
    -   [ ] Define child routes for Inventory and Quotations.

4.  **Feature: Inventory**
    -   [ ] Create `LocationListComponent`.
    -   [ ] Connect to `InventoryService` to fetch data.

5.  **Feature: Quotations**
    -   [ ] Create `QuotationListComponent`.
    -   [ ] Connect to `QuotationService` to fetch data.

6.  **Docker Integration**
    -   [ ] Create `Dockerfile.frontend` (Node build + Nginx serve).
    -   [ ] Update `docker-compose.yml` to include `frontend` service.
