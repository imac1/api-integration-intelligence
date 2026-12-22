# API Integration Intelligence Platform
Evidence-driven API integration analysis for a fictional online marketplace. A hands-on portfolio project spanning technical business analysis, REST development, data mapping, quality engineering and technical documentation.

**Starter v0.1 — local single-user lab. No live payments. Stripe sandbox verification pending.** Local mock is deterministic and is not a Stripe emulator.

## Quick start (macOS / Linux)
Requires Python 3.12, terminal and a browser. From the extracted project directory:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```
On Windows activate with `.venv\Scripts\Activate.ps1`. Open http://127.0.0.1:8000 for dashboard and http://127.0.0.1:8000/docs for interactive REST API reference. Click Run mock assessment. Reports are persisted at evidence/runs.sqlite. No Stripe account needed. Use Ctrl-C to stop.

## Real sandbox run (optional)
Create an isolated Stripe sandbox and a test-only API credential through Stripe Dashboard. Never use live credentials or actual card data. In the repository root with venv active:
```bash
read -rs "STRIPE_TEST_KEY?Stripe test key: " # zsh (macOS); see bash alternative below
export STRIPE_TEST_KEY
python -m scripts.run_sandbox --confirm-test-writes
unset STRIPE_TEST_KEY
```
For bash use `read -rsp 'Stripe test key: ' STRIPE_TEST_KEY; echo; export STRIPE_TEST_KEY`.
The explicit command **creates a synthetic USD 20 PaymentIntent and a USD 5 partial refund**, plus negative probes, in your sandbox. No real money is moved. It runs once, exits nonzero on any failure/skip/error, and captures sanitized results. Use the dashboard after refresh to inspect the latest run. Review Stripe Workbench by request ID. Account permissions, currency, version or outcomes can differ. The HTTP dashboard cannot launch sandbox calls. No test key provided or used in preparing this repository.

## API usage
```bash
curl -s -X POST http://127.0.0.1:8000/api/contracts/analyze -H 'Content-Type: application/json' --data-binary @contracts/stripe-assessment-sample.json
curl -s -X POST http://127.0.0.1:8000/api/mapping/amount -H 'Content-Type: application/json' -d '{"amount":"20.00","currency":"USD"}'
curl -s -X POST http://127.0.0.1:8000/api/capacity -H 'Content-Type: application/json' -d '{"records":30000,"page_size":100,"requests_per_second":5,"window_seconds":7200}'
curl -s -X POST http://127.0.0.1:8000/api/runs
```

## Analysis deliverables
- [Architecture + stack decision](docs/architecture.md)
- [Business requirements](docs/business-requirements.md) and [functional specification](docs/functional-specification.md)
- [BPMN process](docs/process-model.bpmn) — editable with a BPMN modeler such as Camunda Modeler; non-executable
- [Data mapping](docs/data-mapping.csv), [fit-gap & risks](docs/fit-gap-analysis.md), [structured register](docs/findings.json)
- [Backlog](docs/backlog.csv) (epics, stories, estimates, dependencies, acceptance criteria), [test cases](docs/test-cases.csv), [test strategy](docs/test-strategy.md)
- [Target payment process](docs/payment-process.md), [sources and limitations](docs/sources.md), [verification report](docs/verification.md)

## Suggested hands-on sequence
1. Explore Swagger and run the offline suite; inspect evidence and change one test.
2. Open BPMN in a modeler, trace each finding to a requirement and test.
3. Run sandbox CLI in your own test account; compare actual vs expected. Save sanitized run evidence only after review.
4. Implement signed webhook inbox and cursor pagination as backlog stories. Add regression tests.
5. Present a conditional fit-gap recommendation; never claim readiness from mock passes alone.

## Local Git preparation
```bash
git init -b main
git add .
git status
git commit -m "Initial API integration assessment MVP"
```
Do not configure remote or push until you've reviewed secrets, evidence and licensing and decided on repository visibility. GitHub Actions workflow is supplied but has not run on GitHub. Backlog CSV is planning input, not automatically imported to GitHub Projects. No license chosen yet; select your own before publishing.

## Implementation boundary
Implemented: OpenAPI operation inventory (not full validation), exact minor unit mapping, capacity estimate, fixed provider suite, source-labelled SQLite evidence, report endpoint, static findings and dashboard. Deferred: full contract validation/diff, generic provider onboarding, webhook receiver/dedup, actual reconciliation, production hardening, authentication, deployment, full refund-note persistence. Free local tools; optional Stripe sandbox account required; no paid AI or hosting needed.
