# Inventory Core Specification

## ADDED Requirements

### Requirement: Ledger Transactionality
The inventory system MUST track all stock movements using a double-entry ledger model to ensure financial auditability and traceability.

#### Scenario: Receiving goods from a supplier
- **Given** a Purchase Order `PO-101` for 100 units of `Fabric-A`.
- **When** the goods are received at `Warehouse-Main`.
- **Then** a `StockTransaction` is created with reference `PO-101`.
- **And** a `LedgerEntry` is created crediting `Supplier-External` with -100 units.
- **And** a `LedgerEntry` is created debiting `Warehouse-Main` with +100 units.
- **And** the sum of all `LedgerEntry` quantities for this transaction is 0.

#### Scenario: Transferring stock between warehouses
- **Given** 50 units of `Fabric-A` at `Warehouse-Main`.
- **When** a transfer of 20 units to `Shop-Downtown` is executed.
- **Then** a `StockTransaction` is created.
- **And** `Warehouse-Main` is credited (decreased) by 20.
- **And** `Shop-Downtown` is debited (increased) by 20.

### Requirement: Concurrency Safety
Inventory updates MUST prevent race conditions when multiple users attempt to move stock for the same item simultaneously.

#### Scenario: Concurrent stock deduction
- **Given** item `T-Shirt-Blue` has 10 units in stock (version 1).
- **When** User A attempts to sell 5 units (reading version 1).
- **And** User B attempts to sell 8 units (reading version 1) simultaneously.
- **Then** the first transaction succeeds and increments version to 2.
- **And** the second transaction fails with a `ConcurrentUpdateError` because it tried to update version 1.
