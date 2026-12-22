# Business requirements — fictional Northstar online marketplace
## Problem
The operations team must decide whether Stripe can support order collection and partial refunds before committing to an integration. The project is an analyst assessment tool, not a payment checkout.

## Stakeholders and scope
Product Owner owns payment scope and acceptance; Operations Lead owns refund decisions; Integration Engineer owns API transformations and retries; QA Lead owns reproducibility; Security Lead owns credential and event verification. These are fictional roles, not real approvals. Assumptions: 30,000 daily reconciliation records, two-hour batch window, 5 requests/second allocated, USD/EUR/RON/JPY minor-unit analysis; live sandbox suite uses USD only.

| ID | Business need | Success criterion |
|---|---|---|
| BR-01 | Evaluate payment and partial refund fit | Every in-scope step has capability, doc link, test or explicit pending test |
| BR-02 | Preserve transaction data correctly | Exact amount conversion, no silent rounding; reason loss explicitly resolved |
| BR-03 | Protect against duplicate and failing transactions | Happy path, duplicate key, mismatch, missing amount, decline, auth and refund error evidenced |
| BR-04 | Estimate batch feasibility | 30,000 / 100 = 300 calls; ideal time 60s at 5 req/s; uncertainty disclosed |
| BR-05 | Maintain audit trail and manage change | Version, UTC run timestamp, outcome, request ID and provenance retained; no secrets |
| BR-06 | Assess event-driven payment confirmation | Signature, duplicate and out-of-order event scenarios planned and assigned; no unsupported go-live claim |

Out of scope: live payments, PCI certification, marketplace payouts/Connect, multi-user access, actual reconciliation, production load tests, complete OpenAPI validation, webhook implementation. Approval gate: sandbox suite observed, critical risks addressed, event tests and production readiness reviewed. Until then recommendation is conditional, NOT GO.
