# Sources and scope
Reviewed 2026-12-22. Original design inspired by supplied article, Ahmed / Analyst Engineering, "How to Analyze an API: The Analyst's Method Before Anyone Writes Integration Code" (user-supplied text; not reproduced). Its five analytical lenses structure the project. Original business scenario, tests and implementation.

- [Stripe sandbox testing](https://docs.stripe.com/testing): use synthetic test methods, do not load test sandbox.
- [PaymentIntent creation](https://docs.stripe.com/api/payment_intents/create)
- [Refunds](https://docs.stripe.com/api/refunds/create)
- [Currency units](https://docs.stripe.com/currencies)
- [Idempotency](https://docs.stripe.com/api/idempotent_requests)
- [Webhooks](https://docs.stripe.com/webhooks)
- [Pagination](https://docs.stripe.com/api/pagination)
- [Rate limits](https://docs.stripe.com/rate-limits)
- [Versioning](https://docs.stripe.com/api/versioning): baseline 2026-12-16.endive; configurable via env.
- [Stripe status](https://status.stripe.com/), [Changelog](https://docs.stripe.com/changelog)
- Framework sources in ADR-001.

Documentation is not runtime evidence. Sandbox outcomes, effective version, account-specific permissions and regional currency support must be verified by the repository user. No source contract is claimed to be Stripe's complete specification; included sample is an original minimal teaching contract.
