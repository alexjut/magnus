# Project Context

## Purpose
Build an enterprise-grade modular ERP-lite platform for a clothing company to manage:

Authentication & Role-Based Access Control (RBAC) with strong security.

Inventory Management distinguishing raw materials and finished products, including alerts, stock movements, and traceability.

Quotations with automatic numbering, inventory-linked line items, and pricing rules, designed to scale into purchasing, production, sales, and reporting modules.

Primary goals:

High security, traceability, and auditability.

Clean architecture with strict modularity, separating views, services, domain logic, and persistence layers.

Scalable and versioned APIs to support an Angular frontend.

Modern engineering practices including automated testing, CI/CD readiness, code quality enforcement, and observability.ricing rules, ready to expand into purchasing, production, sales, and reporting.

Primary goals:

High security and auditability

Clean architecture and strict modularity (apps/modules isolated, views/services separated)

Scalable APIs for an Angular frontend

Modern engineering practices (tests, CI, code quality, observability)

## Tech Stack
- Backend: Python 3.12+, Django 5.x, Django REST Framework
- Authentication: JWT (access and refresh tokens), RBAC
- Database: PostgreSQL 16+
- Frontend: Angular 17+ (standalone components, RxJS)
- Containerization: Docker, Docker Compose
- Async Processing: Celery with Redis
- Caching and Rate Limiting: Redis
- Reverse Proxy: Nginx
- API Documentation: OpenAPI / Swagger (drf-spectacular)
- Observability: Structured logging (JSON), optional Sentry and OpenTelemetry

## Infrastructure & Deployment
- **Cloud Provider Strategy**: Cloud-agnostic design, deployable on AWS, GCP, or Azure.
- **Orchestration**: Kubernetes (K8s) for production/staging, Docker Compose for development.
- **Infrastructure as Code (IaC)**: Terraform or Pulumi for reproducible environment provisioning.
- **Container Registry**: Private registry (ECR/GCR) with image vulnerability scanning.

## Project Conventions

### Code Style
Python code follows PEP 8 with enforced formatting and linting using Ruff and Black-compatible formatting. Type hints are required in service and domain layers. Business logic is prohibited in views and serializers and must reside in services or domain modules.

Angular code uses strict mode with ESLint and Prettier enabled. Each feature is organized in a dedicated module folder using standalone components. Naming conventions are consistent and explicit across backend and frontend.

API responses follow a consistent JSON structure with clear error handling and validation messages. Public-facing identifiers use UUIDs.

### Architecture Patterns
The system follows a modular monolith architecture with clearly separated Django apps per domain. A layered architecture is enforced with API, service, domain, and repository layers.

Business rules are centralized in services and domain modules. Technical events such as audit logging may use signals, while business workflows are orchestrated explicitly through services.

Security is implemented by design, including role-based access control, optional object-level permissions, and full audit trails.

### Architecture Documentation
- **ADRs (Architecture Decision Records)**: Key technical decisions must be documented in `docs/adr` using the Nygard format.
- **Diagrams**: Critical flows (e.g., Inventory Movement, Auth) must be visualized using C4 model diagrams or Sequence diagrams in Mermaid.js.

### Modularity & Reliability Enforcement
- **Strict Module Boundaries**: Modules must NOT import models from other modules directly. Cross-module data access must be done via public Service Interfaces or DTOs to decouple database schemas.
- **Dependency Linting**: Use tools like `import-linter` in CI to enforce architectural layers (e.g., Domain cannot import Infrastructure).
- **Error Handling Standard**: Adopt **RFC 7807 (Problem Details)** for all API errors. Responses must include structured `type`, `title`, `status`, and `detail` fields.
- **Event-Driven Communication**: Use domain events (e.g., `OrderConfirmed`) for side effects between modules to eliminate temporal coupling.

### Testing Strategy
Backend testing uses Pytest and pytest-django, covering service logic, domain rules, and API endpoints. Test data is generated using factories.

Frontend testing uses Jest and Angular Testing Library for component and interaction testing.

All tests must pass in CI pipelines, with increasing coverage targets focused on critical business logic.

### Git Workflow
The repository uses a Git flow-inspired model with main as the stable branch and develop as the integration branch. Feature branches follow the pattern feat/<scope>-<description>.

Commits follow the Conventional Commits specification. All changes require pull requests, automated checks, and code review approval before merging.

### CI/CD Strategy
- **Pipeline Tool**: GitHub Actions or GitLab CI.
- **Stages**:
  - `Lint & Test`: Runs on every commit (Ruff, Black, Pytest, Jest).
  - `Build`: Docker image creation.
  - `Scan`: Security checks (Trivy for containers, SonarQube for code quality).
  - `Deploy`: Automated deployment to Staging on merge to `develop`; Approval-based promotion to Production.
- **Environments**:
  - **Development**: Local Docker Compose.
  - **Staging**: Mirror of production with obfuscated data for QA.
  - **Production**: High-availability environment.

## Domain Context
The platform is designed for a clothing company that manages both raw materials and finished products.

Raw materials include fabrics, inks, threads, labels, and packaging. Finished products include t-shirts, hoodies, and sweaters with size and color variants.

Inventory management must support stock movements such as purchases, production consumption, adjustments, and transfers, with full traceability.

Quotations must automatically generate unique quotation numbers and allow line items linked to inventory, supporting both ready-made products and production-based estimates.

## Important Constraints
The system must enforce high security standards including strong authentication, role-based authorization, rate limiting, and protection against brute-force attacks.

All critical operations must be transactional to ensure data integrity, especially inventory movements and quotation confirmation.

The architecture must be scalable to support future modules without breaking existing contracts.

Data handling must comply with good practices for personal data protection and audit requirements.

## Security & Compliance
- **Secret Management**: No hardcoded secrets. Use HashiCorp Vault or Cloud Secret Manager; `.env` files only for local dev.
- **Network Security**: Private subnets for implementation, Nginx reverse proxy with strictly configured CORS and CSP headers.
- **Vulnerability Management**: Automated dependencies scanning (Dependabot/Renovate) and container scanning.

## Data Strategy
- **Backups**: Automated daily encrypted backups of PostgreSQL databases with Point-in-Time Recovery (PITR).
- **Disaster Recovery**: RTO (Recovery Time Objective) and RPO (Recovery Point Objective) defined for business continuity.
- **Migrations**: Zero-downtime database migrations where possible.
- **Seeding**: Automated seed scripts for populating reference data (countries, basic roles) and fake data for staging.

## Core Engineering & Data Integrity Patterns
To ensure enterprise-grade reliability without over-engineering, we adopt these specific patterns:

- **Double-Entry Inventory System**: 
  - Traceability is paramount. Every stock change must be a transaction between two locations (e.g., `Supplier` -> `Warehouse`, `Warehouse` -> `Customer`).
  - **Implementation**: Avoid simple `quantity = quantity - 1`. Use a transactional ledger model similar to accounting/ERPNext.

- **Finite State Machines (FSM)**:
  - Critical flows (Quotations, Orders) must use defined state machines (e.g., `django-fsm`) to prevent invalid transitions.
  - **Rule**: No ad-hoc status updates. Transitions must be strictly defined (e.g., `DRAFT` -> `SENT` only allowed if items > 0).

- **Concurrency Control**:
  - **Optimistic Locking**: Use version fields (`version_id`) on high-concurrency models (Inventory) to prevent "lost updates" race conditions without heavy database locking.

- **Safety Nets**:
  - **Soft Deletes**: Use `is_active` flags instead of SQL `DELETE` for business-critical data (products, prices, histories) to preserve audit trails.
  - **Historical Models**: Store snapshots of pricing/quotations upon confirmation to prevent data mutation issues later.

## External Dependencies
Redis for caching, background jobs, and rate limiting.

Email or messaging service for inventory and quotation alerts.

Optional object storage service for document management.

Optional error tracking and observability tools such as Sentry and OpenTelemetry.
