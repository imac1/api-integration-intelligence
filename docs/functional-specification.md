# Functional and non-functional specification
| ID | BR | Behavior and acceptance | Implementation |
|---|---|---|---|
| FR-01 | BR-01 | Given an OpenAPI 3.x JSON, return method/path/operation ID/response codes; invalid structure returns 422 | POST /api/contracts/analyze; inventory only, no ref resolution |
| FR-02 | BR-02 | USD 20.00 -> 2000, JPY 20 -> 20; unsupported currencies or fractional minor units return 422 | POST /api/mapping/amount |
| FR-03 | BR-03 | Run fixed payment/refund suite, compare expected HTTP and selected business assertions, mark PASS/FAIL/ERROR/SKIP | POST /api/runs mock; explicit CLI sandbox |
| FR-04 | BR-04 | Given record count, page size, throughput and window, return ceil(records/page size), ideal seconds and result | POST /api/capacity |
| FR-05 | BR-05 | Persist each run and generate a Markdown summary for valid ID, 404 otherwise | GET /api/runs; GET /api/runs/{id}/report |
| FR-06 | BR-01 | Display fit-gap findings including pending verification | GET /api/findings and dashboard |
| FR-07 | BR-06 | Verify signature on raw webhook body, durably deduplicate event ID, reconcile authoritative provider state irrespective of delivery order | Planned, not implemented |
| FR-08 | BR-02 | Preserve long refund reason internally; only map approved enum to Stripe, do not truncate | Planned for integration, not assessment runtime |
| FR-09 | BR-05 | Compare pinned API contract versions and flag removed required capabilities/changed types | Planned |

NFR-01 Security: CLI rejects live-key prefixes before HTTP requests; no raw response bodies or credentials in persisted evidence. NFR-02 Reliability: HTTP requests have 15-second timeout; transport errors recorded without automatic retries. NFR-03 Reproducibility: mock suite requires no network; pinned dependencies; CI runs offline unit tests after installation. NFR-04 Capacity: hypothetical 2h reconciliation, validate provider limits and reserve margin before integration; mock elapsed times are not Stripe latency. NFR-05 Privacy: use synthetic order references; do not enter card data/PII; local SQLite, delete evidence when no longer needed (manual MVP policy). NFR-06 Portability: Python 3.12, local browser; no paid services.

## Business rules
- Successful payment evidence requires status succeeded, correct amount, test mode and PaymentIntent ID.
- Same key + same request should return same payment ID; changed parameters should be rejected (observed only in mock until sandbox run).
- Failed payment prerequisite skips dependent checks; errors and skips never count as passes.
- Refund status pending is not accepted as success for this test; investigate if observed.
- No aggregate fit percentage: a critical unresolved gap blocks an unconditional recommendation.
