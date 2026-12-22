# Fit-gap and decision log
Authoritative structured register: [findings.json](findings.json). Each finding links to requirement, test, source, owner and current evidence. None is approved by a real stakeholder. Target: resolve before integration approval.

| Step | Capability | Finding | Evidence |
|---|---|---|---|
| Collect card payment | POST /v1/payment_intents | FG-01/02 | TC-01 and UT-01 |
| Determine final outcome | payment_intent.succeeded event | FG-05 | MAN-01 to MAN-03 pending |
| Partially refund | POST /v1/refunds | FG-01 | TC-06 |
| Record customer-service reason | refund.reason + internal note | FG-03 | TC-07; note storage pending |
| Reconcile | GET /v1/balance_transactions | FG-06 | UT-02; MAN-04 pending |
| Review version and access | Stripe-Version; restricted key | FG-07 | UT-05 and TC-08 |

## Risk register
| Risk | Impact | Mitigation | Owner | Gate |
|---|---|---|---|---|
| Duplicate money movement | High | Stable operation key, bounded retries, reconciliation | Integration Engineer | Before integration |
| Lost refund explanation | High | Internal note storage and controlled enum | Operations Lead | Before integration |
| False paid status | High | Verified events and authoritative state | Security Lead | Before integration |
| Sandbox mistaken for live | High | Label mode; no production traffic or load test | QA Lead | All runs |
| Throttling | Medium | Budget, cursor checkpoints, backoff and jitter (future) | Integration Engineer | Before batch rollout |
| Breaking API change | High | Version pin, contract regression, changelog review | Integration Engineer | Before release |

## Capacity
30,000 records / 100 per page = 300 calls minimum. With 5 calls/s allocated, the ideal lower bound is 60 s versus 7,200 s required. Stripe documents sandbox global capacity of 25 calls/s and generally 25 calls/s per endpoint; shared usage and endpoint-specific limits may reduce actual throughput. Do not equate ideal math with SLA. Local mocks are for performance simulation, not Stripe load testing.

## Recommendation
Proceed only with sandbox proof of concept. Production readiness is blocked by event handling, remaining permissions, refund-note decision, data protection and reconciliation validation. No real provider execution has occurred during starter preparation.
