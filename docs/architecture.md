# Architecture and ADR-001: backend choice
Status: accepted for MVP, 2026-12-22.

| Criterion (weight) | Spring Boot | NestJS | FastAPI |
|---|---:|---:|---:|
| Fast solo implementation (30) | 3 | 4 | 5 |
| Schema/API tooling (25) | 4 | 4 | 5 |
| Testability (20) | 5 | 4 | 5 |
| Enterprise Java career signal (15) | 5 | 3 | 3 |
| Minimal local setup (10) | 3 | 4 | 5 |
| Weighted score / 5 | 3.95 | 3.85 | 4.70 |

Scores are design judgments, not benchmarks. Spring Boot: Java 21, DI, mature JUnit/REST client ecosystem, excellent enterprise positioning, more scaffolding. NestJS: TypeScript, modules/decorators, Swagger integration, shared frontend/backend language; excellent when TypeScript is primary. FastAPI: Pydantic schemas, automatic API docs, HTTPX and compact test harness; best time-to-evidence for this project. All can be free locally, deployment costs vary. Reassess if Java hiring portfolio becomes primary or existing enterprise JVM integration is required.

Sources: [Spring testing](https://docs.spring.io/spring-boot/reference/testing/spring-boot-applications.html), [Nest Swagger](https://docs.nestjs.com/openapi/introduction), [FastAPI tests](https://fastapi.tiangolo.com/tutorial/testing/).

## Component view
```mermaid
flowchart LR
  A[Local analyst browser] --> B[FastAPI REST and dashboard]
  B --> C[Contract inventory and mapping]
  B --> D[Assessment runner]
  D --> E[HTTPX mock transport]
  F[Explicit CLI sandbox command] --> D
  D --> G[Stripe sandbox via HTTPS]
  D --> H[SQLite evidence]
  B --> H
  B --> I[Findings register and Markdown reports]
```
Only CLI permits sandbox writes; the browser triggers mock only. No user-supplied host, redirects or arbitrary card data. Evidence is allowlisted. SQLite is local single-user storage; no login or multi-tenant access control. Bind localhost only; never deploy this starter publicly. A future adapter interface can support multiple providers, then PostgreSQL, secure credential storage, auth/RBAC, queues and asynchronous execution. No arbitrary OpenAPI references are fetched.

## Sequence
```mermaid
sequenceDiagram
  actor Analyst
  participant UI as API/Dashboard
  participant Runner
  participant Provider as Mock or Sandbox
  participant DB as Evidence store
  Analyst->>UI: Run mock (or explicit sandbox CLI)
  UI->>Runner: Fixed suite
  Runner->>Provider: Create test payment
  Provider-->>Runner: Status + safe fields
  Runner->>Provider: Repeat key / negative cases / partial refund
  Provider-->>Runner: Responses
  Runner->>DB: Store run with source and case IDs
  Analyst->>UI: Review findings and report
```
