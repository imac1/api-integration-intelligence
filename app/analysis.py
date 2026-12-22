from decimal import Decimal
from math import ceil

def minor_units(amount: Decimal, currency: str) -> int:
    factors = {"usd": 100, "eur": 100, "ron": 100, "jpy": 1}
    if currency.lower() not in factors:
        raise ValueError("Currency outside MVP scope")
    result = amount * factors[currency.lower()]
    if not result.is_finite() or result <= 0 or result != result.to_integral_value():
        raise ValueError("Amount must be positive and exactly representable")
    return int(result)

def capacity(records: int, page_size: int, requests_per_second: float, window_seconds: int):
    calls = ceil(records / page_size)
    seconds = calls / requests_per_second
    return {"calls": calls, "ideal_seconds": seconds, "fits_ideal_window": seconds <= window_seconds,
            "note": "Theoretical lower bound; excludes latency, retries and competing traffic."}

def operations(contract: dict):
    paths = contract.get("paths")
    if not isinstance(paths, dict) or not str(contract.get("openapi", "")).startswith("3."):
        raise ValueError("Expected OpenAPI 3.x JSON with paths")
    result = []
    for path, methods in paths.items():
        if not isinstance(methods, dict):
            raise ValueError("Invalid path item")
        for method, operation in methods.items():
            if method in {"get", "post", "put", "patch", "delete", "head", "options", "trace"}:
                if not isinstance(operation, dict):
                    raise ValueError("Invalid operation")
                result.append({"method": method.upper(), "path": path, "operation_id": operation.get("operationId"),
                               "responses": sorted(operation.get("responses", {}).keys())})
    return result
