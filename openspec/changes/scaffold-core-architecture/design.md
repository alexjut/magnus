# Core Architecture Design

## Double-Entry Inventory Ledger
Instead of a simple `quantity` field on a Product model, we adapt the **Double-Entry Accounting** principle to inventory.

### Conceptual Model
-   **Stock Transaction**: Represents a movement event (e.g., "Purchase #123").
-   **Ledger Entry**: Represents the impact on a specific "Account" (Location).
-   **Equation**: Sum of all ledger entries for a transaction must be zero (or balanced transfers).

**Example: Moving 10 units from Warehouse A to Shop B**
1.  Debit (Increase) Shop B: +10
2.  Credit (Decrease) Warehouse A: -10

### Database Schema (simplified)
```python
class StockTransaction(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    reference = models.CharField(max_length=100)  # e.g., "PO-2024-001"

class LedgerEntry(models.Model):
    transaction = models.ForeignKey(StockTransaction, ...)
    product = models.ForeignKey(Product, ...)
    location = models.ForeignKey(Location, ...)
    quantity = models.DecimalField(...)  # Positive for IN, Negative for OUT
```

## Finite State Machines (FSM)
We will use `django-fsm` to enforcing state transitions.

### Pattern
Transitions are defined as methods with decorators that specify:
1.  **Source State**: What state must the object be in?
2.  **Target State**: What state will it move to?
3.  **Conditions**: What checks must pass? (e.g., `can_confirm_order`)

```python
@transition(field=status, source='DRAFT', target='SENT', conditions=[has_items])
def send_quotation(self):
    # Side effects (email sending) happen here
    pass
```

## Strict Modularity Enforcement
We will use **Import Linter** configuration to ban imports between sibling domain modules.
-   `inventory` cannot import `quotations`.
-   `quotations` cannot import `inventory`.
-   Both can import form `core` (shared kernel).
-   Communication happens via **Service Layer** or **Events**.
