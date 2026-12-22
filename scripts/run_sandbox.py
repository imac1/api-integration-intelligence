"""Run from repository root: python -m scripts.run_sandbox --confirm-test-writes"""
import argparse
import json
from app.provider import run_suite
from app.store import save

parser = argparse.ArgumentParser(description="Creates a test PaymentIntent and partial refund in your Stripe sandbox.")
parser.add_argument("--confirm-test-writes", action="store_true", required=True)
args = parser.parse_args()
try:
    result = save(run_suite("sandbox"))
except ValueError as exc:
    parser.error(str(exc))
print(json.dumps(result, indent=2))
raise SystemExit(0 if all(row["outcome"]=="PASS" for row in result["results"]) else 1)
