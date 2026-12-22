"""Fixed, sandbox-only assessment suite. Never accept arbitrary URLs or card data."""
import os
import time
import uuid
import httpx

API_VERSION = "2026-12-16.endive"

class MockStripe:
    """Small deterministic model, not an emulator or proof of Stripe behavior."""
    def __init__(self):
        self.keys = {}
    def __call__(self, request):
        from urllib.parse import parse_qs
        form = {k: v[0] for k, v in parse_qs(request.content.decode()).items()}
        key = request.headers.get("Idempotency-Key")
        def respond(code, data):
            return httpx.Response(code, json=data, headers={"Request-Id": "mock-" + uuid.uuid4().hex[:8]})
        if request.headers.get("Authorization") == "Bearer invalid":
            return respond(401, {"error": {"type": "invalid_request_error"}})
        if key in self.keys:
            previous, response = self.keys[key]
            if previous != form:
                return respond(400, {"error": {"type": "idempotency_error"}})
            return respond(*response)
        if request.url.path == "/v1/payment_intents":
            if "amount" not in form or form.get("currency") != "usd":
                return respond(400, {"error": {"type": "invalid_request_error"}})
            if form.get("payment_method") == "pm_card_visa_chargeDeclined":
                return respond(402, {"error": {"code": "card_declined"}})
            data = {"id": "pi_mock_" + uuid.uuid4().hex, "status": "succeeded", "amount": int(form["amount"]), "livemode": False}
        elif request.url.path == "/v1/refunds":
            if form.get("reason") not in {"duplicate", "fraudulent", "requested_by_customer"}:
                return respond(400, {"error": {"type": "invalid_request_error"}})
            data = {"id": "re_mock_" + uuid.uuid4().hex, "amount": int(form["amount"]), "status": "succeeded", "livemode": False}
        else:
            return respond(404, {"error": {"type": "invalid_request_error"}})
        self.keys[key] = (form, (200, data))
        return respond(200, data)

def run_suite(mode="mock", *, transport=None):
    if mode not in {"mock", "sandbox"}:
        raise ValueError("Unknown mode")
    key = "mock" if mode == "mock" else os.getenv("STRIPE_TEST_KEY", "")
    if mode == "sandbox" and not key.startswith(("sk_test_", "rk_test_")):
        raise ValueError("A Stripe test-only secret/restricted key is required")
    version = os.getenv("STRIPE_API_VERSION", API_VERSION)
    evidence = []
    run_id = uuid.uuid4().hex
    if mode == "mock":
        transport = httpx.MockTransport(MockStripe())
    with httpx.Client(base_url="https://api.stripe.com", transport=transport, timeout=15,
                      follow_redirects=False, trust_env=False,
                      headers={"Authorization": f"Bearer {key}", "Stripe-Version": version}) as client:
        def send(case, path, form, idem, expected, check=lambda d: True, invalid=False):
            start = time.perf_counter()
            headers = {"Idempotency-Key": idem}
            if invalid:
                headers["Authorization"] = "Bearer invalid"
            try:
                response = client.post(path, data=form, headers=headers)
                data = response.json()
                if not isinstance(data, dict):
                    raise ValueError("Unexpected response")
                ok = response.status_code == expected and check(data)
                error = data.get("error", {})
                # Allowlist evidence fields: never write raw bodies, auth, payment secrets or PII.
                summary = {k: data[k] for k in ("id", "status", "amount", "currency", "livemode") if k in data}
                summary["error"] = {k: error[k] for k in ("type", "code", "decline_code") if k in error}
                evidence.append({"case": case, "outcome": "PASS" if ok else "FAIL", "method": "POST",
                                 "path": path, "request_fields": form, "expected_status": expected,
                                 "actual_status": response.status_code, "response": summary,
                                 "request_id": response.headers.get("Request-Id"),
                                 "api_version": response.headers.get("Stripe-Version", version),
                                 "elapsed_ms": round((time.perf_counter()-start)*1000, 2)})
                return data if ok else {}
            except (httpx.HTTPError, ValueError):
                evidence.append({"case": case, "outcome": "ERROR", "path": path,
                                 "expected_status": expected, "note": "Transport or response error; no automatic retry."})
                return {}
        p = "/v1/payment_intents"
        payload = {"amount": 2000, "currency": "usd", "payment_method": "pm_card_visa",
                   "payment_method_types[]": "card", "confirm": "true", "metadata[order_ref]": "demo-" + run_id}
        idem = run_id + "-create"
        first = send("TC-01", p, payload, idem, 200,
                     lambda d: d.get("status") == "succeeded" and d.get("amount") == 2000 and d.get("livemode") is False and str(d.get("id","")).startswith("pi_"))
        if first:
            send("TC-02", p, payload, idem, 200, lambda d: d.get("id") == first["id"])
            send("TC-03", p, dict(payload, amount=2100), idem, 400, lambda d: d.get("error", {}).get("type") == "idempotency_error")
            refund = {"payment_intent": first["id"], "amount": 500, "reason": "requested_by_customer"}
            send("TC-06", "/v1/refunds", refund, run_id+"-refund", 200,
                 lambda d: d.get("amount") == 500 and d.get("livemode") is False and d.get("status") == "succeeded")
            send("TC-07", "/v1/refunds", dict(refund, reason="damaged item"), run_id+"-reason", 400)
        else:
            for case in ("TC-02", "TC-03", "TC-06", "TC-07"):
                evidence.append({"case": case, "outcome": "SKIP", "note": "Successful test payment prerequisite absent"})
        send("TC-04", p, {k:v for k,v in payload.items() if k != "amount"}, run_id+"-missing", 400)
        send("TC-05", p, dict(payload, payment_method="pm_card_visa_chargeDeclined"), run_id+"-decline", 402,
             lambda d: d.get("error", {}).get("code") == "card_declined")
        send("TC-08", p, payload, run_id+"-auth", 401, invalid=True)
    return {"run_id": run_id, "mode": mode, "requested_api_version": version, "results": evidence}
