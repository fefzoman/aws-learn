import unittest

from labs.capstone import diagnosis, verify
from labs.delivery import RECORDS, evidence
from labs.models import recovery, rotation
from labs.request_path import load, trace


class RequestPath(unittest.TestCase):
    def test_blind_cases_and_minimal_repairs(self):
        for id, boundary, restorations in [
            ("01", "trust", ("caller",)), ("02", "session", ("now",)),
            ("03", "transport", ("return_routes",)), ("04", "endpoint", ("endpoint_actions",)),
            ("05", "object", ("object_key",)), ("06", "key", ("key_access",)),
            ("07", "transport", ("return_routes", "key_access")),
        ]:
            with self.subTest(ticket=id):
                request, logs = diagnosis(id)
                result = trace(request)
                self.assertFalse(result["allowed"])
                self.assertEqual(result["trace"][-1]["boundary"], boundary)
                self.assertGreaterEqual(len(logs), 2)
                repaired, _ = diagnosis(id, restorations)
                requests = load("request")
                requests[load("diagnoses")[id]["actor"]] = repaired
                check = verify(requests)
                self.assertTrue(check["delivery_gate"])
                self.assertTrue(check["reader"]["allowed"])
                negative = check["unrelated_prefix"]
                self.assertFalse(negative["allowed"])
                self.assertEqual(negative["trace"][-1]["boundary"], "object")

    def test_route_repair_exposes_key_denial_not_success(self):
        request, _ = diagnosis("07", ("return_routes",))
        result = trace(request)
        self.assertFalse(result["allowed"])
        self.assertEqual(result["trace"][-1]["boundary"], "key")
        self.assertEqual(next(x for x in result["trace"] if x["boundary"] == "transport")["verdict"], "pass")

    def test_reading_wrong_attempt_is_not_a_delivery(self):
        requests = load("request")
        requests["reader"]["object_key"] = "inventory/orders/older-attempt.txt"
        result = verify(requests)
        self.assertTrue(result["reader"]["allowed"])
        self.assertFalse(result["delivery_gate"])
        self.assertIsNone(result["delivery"]["observed_utc"])

    def test_both_callers_agree_on_stale_opportunity(self):
        requests = load("request")
        for caller in requests.values():
            caller["object_key"] = caller["object_key"].replace("T12:00:00Z", "T11:50:00Z")
        result = verify(requests)
        self.assertTrue(result["reader"]["allowed"])
        self.assertFalse(result["delivery_gate"])
        self.assertEqual(result["delivery"]["body_verdict"], "pass")
        self.assertEqual(result["delivery"]["delivery_verdict"], "fail")

    def test_other_structured_inputs(self):
        base = load("request")["writer"]
        result = trace(base)
        self.assertTrue(result["allowed"])
        self.assertEqual([x["boundary"] for x in result["trace"]],
                         ["trust", "issuance", "transport", "session", "endpoint", "object", "key"])
        for fields, boundary in [
            ({"trusted_caller": "inventory/reader"}, "trust"),
            ({"issued_at": 101}, "issuance"), ({"expires_at": 100}, "session"),
            ({"source_ip": "192.0.2.1"}, "transport"), ({"endpoint_ip": "192.0.2.2"}, "transport"),
            ({"forward_routes": {}}, "transport"), ({"endpoint": "other"}, "object"),
            ({"approved_endpoint": "other"}, "object"), ({"identity_prefixes": []}, "object"),
            ({"identity_action": "s3:GetObject"}, "object"),
            ({"bucket_denied_prefixes": ["inventory/orders/"]}, "object"),
            ({"key_id": "other"}, "key"),
            ({"action": "s3:GetObject"}, "endpoint"),
        ]:
            with self.subTest(fields=fields):
                denied = trace(base | fields)
                self.assertFalse(denied["allowed"])
                self.assertEqual(denied["trace"][-1]["boundary"], boundary)
        for fields in [{"action": "s3:ListBucket"}, {"session_policy": {}}, {"key_access": {}},
                       {"now": "100"}, {"endpoint_ip": "2001:db8::1"}]:
            self.assertIsNone(trace(base | fields)["allowed"])


class Delivery(unittest.TestCase):
    def test_exchange_contract(self):
        fixture = load("delivery-v1")
        start = fixture["scheduled_utc"]
        observation = {key: fixture[key] for key in ("source", "scheduled_utc", "attempt_id", "observed_utc")}
        body = RECORDS.read_bytes()

        def result(raw=body, observed=observation):
            return evidence("orders", start, "a1", raw, observed)

        self.assertEqual(result(), fixture)
        self.assertIsNone(result(observed=None)["observed_utc"])
        self.assertEqual(result(observed=None)["delivery_verdict"], "unknown")
        self.assertEqual(result(observed=observation | {"observed_utc": None})["delivery_verdict"], "unknown")
        self.assertEqual(result(raw=None, observed=None)["body_verdict"], "unknown")
        for timestamp, verdict in [("11:59:59", "fail"), ("12:00:00", "pass"),
                                   ("12:09:59", "pass"), ("12:10:00", "fail")]:
            self.assertEqual(result(observed=observation | {"observed_utc": f"2030-01-01T{timestamp}Z"})
                             ["delivery_verdict"], verdict)
        for field in ("source", "scheduled_utc", "attempt_id"):
            self.assertEqual(result(observed=observation | {field: "different"})["delivery_verdict"], "fail")
        for raw in (b"101\n103", b"101\n102\n102", b"101\n102\n103\n\n",
                    b"101\r\n102\r\n103\r\n", b"101\n102\n103\0", b"101\n102\n103\n104"):
            self.assertEqual(result(raw)["body_verdict"], "fail")
            self.assertEqual(result(raw)["delivery_verdict"], "fail")
        self.assertEqual(result(b"103\n101\n102")["delivery_verdict"], "pass")

    def test_recovery_and_rotation(self):
        for case, expected in [
            ("repair", (14, 0, 180, 540, 0, 0, 540, "12:09:00Z")),
            ("fault", (8, 4, 240, 600, 1, 600, 1080, "12:18:00Z")),
        ]:
            actual = recovery(case)
            self.assertEqual((actual["detection_s"], actual["promotion_s"], actual["reconnection_s"],
                              actual["reconciliation_s"]), (60, 80, 40, 180))
            self.assertEqual(tuple(actual[k] for k in (
                "surviving_slots", "unserved_slots", "replay_s", "seconds", "unrecovered_keys",
                "rpo_gap_s", "rto_elapsed_s")) + (actual["first_fresh_utc"][11:],), expected)
        fault = rotation("fault")
        repaired = rotation("repair")
        self.assertEqual(repaired["steps"][:len(fault["steps"])], fault["steps"])
        self.assertFalse(fault["new_login"])
        self.assertTrue(repaired["new_login"])
        self.assertEqual(repaired["steps"][-1]["step"], "evict cache and probe fresh login")
