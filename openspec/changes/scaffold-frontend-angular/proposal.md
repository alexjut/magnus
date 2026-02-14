# Scaffold Frontend Angular

This proposal focuses on establishing the Angular 17+ implementation for the Antigravity ERP.

## Motivation
With a robust Backend API (`scaffold-api-docker`) now available, we need a modern, type-safe Frontend to allow users to interact with Inventory and Quotations without relying on the Django Admin.

## Goals
1.  **Initialize Angular Project**: Set up a clean Angular 17+ workspace with Standalone Components.
2.  **Type-Safe API Client**: Auto-generate Angular services/interfaces from the generated `schema.yml`.
3.  **Modular Architecture**: Establish a folder structure that mirrors the Backend (Inventory, Quotations).
4.  **UI Foundation**: Setup a basic layout (Navbar, Sidebar) and routing.

## Scope
-   **Tech**: Angular 17+, RxJS, TailwindCSS (optional, or plain CSS as per rules), OpenAPI Generator.
-   **Features**:
    -   Inventory: List Locations.
    -   Quotations: List Quotations.
-   **Infrastructure**: `nginx.conf` for serving the frontend in Docker.
