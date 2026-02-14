# Tasks

1.  **Setup Core Foundations**
    -   [ ] Install `django-fsm`, `django-import-linter`, and `drf-standardized-errors`.
    -   [ ] Configure `import-linter` to ban imports between `inventory` and `quotations`.
    -   [ ] Create `core` app with `SoftDeleteModel` and `AuditModel` abstract base classes.
    -   [ ] Configure DRF exception handler to output RFC 7807 responses.

2.  **Implement Inventory Ledger**
    -   [ ] Create `inventory` app.
    -   [ ] Implement `Location` model (Warehouses, Virtual Locations).
    -   [ ] Implement `StockTransaction` and `LedgerEntry` models.
    -   [ ] Implement `InventoryService` with `transfer(source, target, item, qty)` method.
    -   [ ] Add `version` field to models for Optimistic Locking.

3.  **Implement Process Control**
    -   [ ] Create `quotations` app.
    -   [ ] Implement `Quotation` model using `FSMField` for status.
    -   [ ] Define transitions (`draft` -> `sent`, `sent` -> `accepted`).
    -   [ ] Add validation checks (guards) for transitions.
