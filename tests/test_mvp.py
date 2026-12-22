import json
import os
import tempfile
import unittest
from unittest.mock import patch
from decimal import Decimal
from pathlib import Path
from fastapi.testclient import TestClient
from app.analysis import minor_units, capacity, operations
from app.provider import run_suite
from app.main import app

class MvpTests(unittest.TestCase):
    def test_UT01_money(self):
        for amount,currency,expected in [("20.00","USD",2000),("20","JPY",20),("2.37","RON",237)]:
            self.assertEqual(minor_units(Decimal(amount),currency),expected)
        for amount,currency in [("1.001","usd"),("1.5","jpy"),("0","usd"),("1","xyz")]:
            with self.assertRaises(ValueError): minor_units(Decimal(amount),currency)

    def test_UT02_capacity(self):
        self.assertEqual(capacity(30000,100,5,7200)["ideal_seconds"],60)
        self.assertEqual(capacity(101,100,1,1)["calls"],2)

    def test_UT03_contract(self):
        sample=json.loads(Path("contracts/stripe-assessment-sample.json").read_text())
        self.assertEqual(len(operations(sample)),3)
        client=TestClient(app)
        self.assertEqual(client.post("/api/contracts/analyze",json=sample).json()["operation_count"],3)
        self.assertEqual(client.post("/api/contracts/analyze",json={}).status_code,422)

    def test_TC01_to_TC08_mock(self):
        run=run_suite()
        self.assertEqual(run["mode"],"mock")
        self.assertEqual(len(run["results"]),8)
        self.assertTrue(all(r["outcome"]=="PASS" for r in run["results"]),run)
        cases={r["case"]:r for r in run["results"]}
        self.assertEqual(cases["TC-01"]["response"]["id"],cases["TC-02"]["response"]["id"])
        self.assertEqual(cases["TC-03"]["actual_status"],400)
        self.assertNotIn("Authorization",json.dumps(run))

    def test_UT04_persistence_report(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(os.environ,{"EVIDENCE_DB":td+"/test.sqlite"}):
            client=TestClient(app)
            run=client.post("/api/runs").json()
            self.assertEqual(run["mode"],"mock")
            self.assertEqual(client.get("/api/runs").json()[0]["run_id"],run["run_id"])
            report=client.get("/api/runs/"+run["run_id"]+"/report")
            self.assertEqual(report.status_code,200)
            self.assertIn("Mock results",report.text)
            self.assertEqual(client.get("/api/runs/missing/report").status_code,404)

    def test_UT05_live_rejection(self):
        with patch.dict(os.environ,{"STRIPE_TEST_KEY":"sk_live_fake"}):
            with self.assertRaises(ValueError): run_suite("sandbox")

    def test_UT06_dashboard(self):
        client=TestClient(app)
        self.assertIn("Run mock assessment",client.get("/").text)
        self.assertEqual(len(client.get("/api/findings").json()),7)
        self.assertEqual(client.post("/api/mapping/amount",json={"amount":"1.001","currency":"USD"}).status_code,422)
        self.assertEqual(client.post("/api/capacity",json={"records":1,"page_size":0,"requests_per_second":5,"window_seconds":1}).status_code,422)
