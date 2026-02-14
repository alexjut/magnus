# Scaffold Core Architecture

This proposal establishes the foundational "Enterprise-Grade" architecture for the ERP-lite system, focusing on data integrity, reliability, and strict modularity.

## Motivation
To support scalable growth and prevent technical debt, we must move beyond simple CRUD operations. The system requires robust patterns for inventory management (auditability), process flows (preventing invalid states), and architectural discipline (preventing spaghetti code).

## Goals
1.  **Guarantee Inventory Integrity**: Implement a Double-Entry Ledger system so every stock movement is traceable and balanced.
2.  **Enforce Process Correctness**: Use Finite State Machines (FSM) for critical business objects (Quotations, Orders) to prevent illegal transitions.
3.  **Ensure Long-Term Maintainability**: Enforce strict module boundaries and standardize error handling.

## Scope
-   **Inventory Module**: foundational models for Ledger, Transactions, and Accounts.
-   **Core Module**: abstract base models for Soft Deletes, Audit Trails, and Optimistic Locking.
-   **Architecture Guidelines**: enforcing `import-linter` rules and RFC 7807 error responses.
