"""File bytes and independently witnessed delivery are separate verdicts."""
from datetime import datetime
from pathlib import Path

RECORDS = Path(__file__).with_name("records.txt")


def rows(body):
    return body.removesuffix(b"\n").split(b"\n")


def valid_rows(records):
    return sorted(records) == [b"101", b"102", b"103"]


def instant(value):
    if not value.endswith("Z"):
        raise ValueError("Expected UTC timestamp ending in Z")
    return datetime.fromisoformat(value[:-1] + "+00:00")


def evidence(source, scheduled_utc, attempt_id, body, observation=None):
    # Observer records the opportunity and attempt retrieved, not merely a file timestamp.
    valid = None if body is None else valid_rows(rows(body))
    observed = observation["observed_utc"] if observation else None
    good = None
    if observed is not None:
        in_window = 0 <= (instant(observed) - instant(scheduled_utc)).total_seconds() < 600
        good = valid is True and in_window and (
            observation["source"], observation["scheduled_utc"], observation["attempt_id"]
        ) == (source, scheduled_utc, attempt_id)
    verdict = {None: "unknown", True: "pass", False: "fail"}
    return {"schema_version": 1, "source": source, "scheduled_utc": scheduled_utc,
            "attempt_id": attempt_id, "observed_utc": observed, "body_verdict": verdict[valid],
            "delivery_verdict": verdict[good]}
