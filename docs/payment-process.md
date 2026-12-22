# Target payment process (conceptual, not implemented)
```mermaid
flowchart TD
  A[Customer places order] --> B[Convert amount and create PaymentIntent]
  B --> C{Provider outcome}
  C -->|Decline or invalid| D[Do not fulfill; return appropriate message]
  C -->|Requires action or processing| E[Await final provider outcome]
  C -->|Succeeded| E
  E --> F[Verify signed webhook and deduplicate]
  F --> G[Reconcile authoritative PaymentIntent status]
  G --> H{Succeeded?}
  H -->|No| E
  H -->|Yes| I[Mark order paid once]
  I --> J{Refund requested?}
  J -->|Yes| K[Validate remaining amount and record full reason]
  K --> L[Submit partial refund with own stable idempotency key]
  L --> M[Reconcile refund status]
  J -->|No| N[Daily reconciliation]
  M --> N
```
For a canceled or failed final payment leave order unpaid; stop waiting and route to operations. A delayed or ambiguous outcome must not create another payment blindly. Final state and reconciliation rules belong to the future integration, not the current assessment suite.
