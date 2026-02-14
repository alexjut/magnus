# Frontend Architecture Design

## Tech Stack
-   **Framework**: Angular 17+ (Stanalone Components).
-   **State Management**: Services + RxJS (Signals optional but encouraged).
-   **Styling**: Vanilla CSS (CSS Modules/ViewEncapsulation) or TailwindCSS (if requested, defaulting to clean CSS for now).
-   **API Client**: `openapi-generator-cli` to consume `http://localhost:8000/api/schema/`.

## Folder Structure
```
src/
  app/
    core/           # Singleton services (Auth, API config)
    layout/         # MainLayout, Sidebar, Navbar
    features/
      inventory/    # Inventory specific components
      quotations/   # Quotations specific components
    shared/         # Reusable UI components
```

## API Integration Pattern
Instead of manually writing `HttpClient.get()`, we will use the generated client:
```typescript
constructor(private inventoryService: InventoryService) {}

ngOnInit() {
  this.inventoryService.inventoryLocationsList().subscribe(locations => ...);
}
```

## Routing Strategy
-   `/` -> Dashboard
-   `/inventory` -> InventoryRoutes
-   `/quotations` -> QuotationRoutes
