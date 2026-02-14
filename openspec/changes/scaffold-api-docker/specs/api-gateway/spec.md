# API Gateway Specification

## ADDED Requirements

### Requirement: Inventory Exposure
The system MUST expose inventory data via a REST API to support external integrations and frontend applications.

#### Scenario: Listing available locations
- **Given** an authenticated user with `inventory.view_location` permission.
- **When** a GET request is made to `/api/v1/inventory/locations/`.
- **Then** the response status is 200 OK.
- **And** the body contains a list of active locations.

#### Scenario: Retrieving audit ledger
- **Given** a Stock Transaction `T1` exists.
- **When** a GET request is made to `/api/v1/inventory/transactions/`.
- **Then** the response includes `T1` and its nested `entries`.

### Requirement: Process Control Exposure
The system MUST expose business process actions (FSM transitions) as explicit API endpoints.

#### Scenario: Sending a quotation via API
- **Given** a Quotation `Q1` in DRAFT status.
- **When** a POST request is made to `/api/v1/quotations/Q1/send/`.
- **Then** the quotation status transitions to SENT.
- **And** the response status is 200 OK.

### Requirement: API Documentation
The system MUST provide an interactive documentation interface for developers.

#### Scenario: Accessing Swagger UI
- **When** a user navigates to `/api/schema/swagger-ui/`.
- **Then** the interactive API documentation page is rendered.
