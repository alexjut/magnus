# Process Control Specification

## ADDED Requirements

### Requirement: Lifecycle Management
Quotations MUST strictly follow a defined lifecycle to prevent invalid business states.

#### Scenario: Sending a draft quotation
- **Given** a Quotation in `DRAFT` state.
- **And** the quotation has at least one line item.
- **When** the `send()` transition is triggered.
- **Then** the state changes to `SENT`.
- **And** a `QuotationSent` event is emitted.

#### Scenario: Preventing modification of sent quotations
- **Given** a Quotation in `SENT` state.
- **When** a user attempts to add a new line item.
- **Then** the operation is rejected with a `BusinessRuleError`.
- **And** the state remains `SENT`.

### Requirement: API Error Standards
All API errors MUST follow RFC 7807 structure.

#### Scenario: Returning a business error
- **Given** an invalid operation (e.g., negative stock).
- **When** the API returns a 400 Bad Request.
- **Then** the response body is a JSON object.
- **And** it contains `type` (URI), `title`, `status`, and `detail`.
- **And** it contains a `code` field for frontend i18n mapping.
