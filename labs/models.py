"""Offline models. None emulate the AWS control or data plane."""
import argparse
import json
if __package__:
    from .delivery import RECORDS, evidence, instant, rows, valid_rows
    from .request_path import load, lookup, trace
else:
    from delivery import RECORDS, evidence, instant, rows, valid_rows
    from request_path import load, lookup, trace


def zones(case):
    demand = 12
    up = {"a", "b"} if case == "baseline" else {"b"}
    per_zone = 14 if case == "repair" else 8
    capacity = len(up) * per_zone
    return {"up": sorted(up), "accepted": min(demand, capacity), "unserved": max(0, demand - capacity)}


def identity(case):
    request = load("request")["writer"]
    if case == "fault":
        request["now"] = 901
    result = trace(request)
    return {**result, "issued": any(event["boundary"] == "issuance" and event["verdict"] == "pass"
                                    for event in result["trace"]),
            "put_object": result["allowed"]}


def organization(case):
    identity_allow = case != "repair"
    guardrail_allow = case != "fault"
    return {"role_allows_delete": identity_allow, "guardrail_allows_delete": guardrail_allow,
            "delete_allowed": identity_allow and guardrail_allow}


def routes(case):
    worker = {"10.42.0.0/16": "local"}
    database = {"10.42.0.0/16": "local"}
    if case == "fault":
        database["10.42.11.0/24"] = "blackhole"
    return {"forward": lookup("10.42.22.19", worker), "return": lookup("10.42.11.17", database)}


def egress(case):
    table = {"0.0.0.0/0": "nat-a" if case == "baseline" else "blackhole"}
    if case == "repair":
        table["192.0.2.0/24"] = "s3-gateway"
    return {"s3": lookup("192.0.2.9", table), "external": lookup("203.0.113.9", table)}


def filters(case):
    port = 49152
    allowed = range(32768, 61000) if case != "fault" else range(5432, 5433)
    return {"outbound_syn": "allow", "stateful_sg_reply": "allow",
            "acl_reply_port": port, "acl_reply": "allow" if port in allowed else "deny"}


def balancing(case):
    targets = {"a": (8080, 8080), "b": (8080, 8080)}
    if case == "fault":
        targets["a"] = (8081, 8080)  # probe port, application listener
    healthy = sorted(name for name, (probe, listener) in targets.items() if probe == listener)
    return {"dns_answers": 2, "healthy_targets": healthy}


def refresh(case):
    required = 3
    ready_old = 3 if case != "fault" else 2
    ready_new = int(case != "fault")
    return {"ready": ready_old + ready_new, "minimum": required,
            "retire_old": ready_new > 0 and ready_old + ready_new - 1 >= required}


def storage(case, fixture=None):
    records = rows((fixture or RECORDS).read_bytes())
    if case == "fault" and len(records) > 1:
        records[-1] = records[0]
    return {"rows": len(records), "valid": valid_rows(records),
            "freshness_proved": False}


def scheduling(case):
    capacity = {"a": 2, "b": 1 if case == "fault" else 2}
    wanted = {"a": 2, "b": 2}
    placed = sum(min(capacity[zone], count) for zone, count in wanted.items())
    return {"placed": placed, "pending": sum(wanted.values()) - placed, "wanted": wanted}


def async_work(case):
    workers = 4 if case == "repair" else 8
    downstream = 4 if case != "baseline" else 8
    batch = 12
    admitted = min(workers, downstream, batch)
    rejected = min(workers, batch) - admitted
    return {"accepted_now": admitted, "queued": batch - min(workers, batch),
            "failure_destination_after_exhaustion": rejected}


def messaging(case):
    retained = [(1, "k1"), (2, "k2"), (3, "k3")]
    checkpoint = 1
    source = retained if case != "fault" else []  # acknowledged, deleted queue entries
    return {"replayed": [key for offset, key in source if offset > checkpoint]}


def reconnect(case):
    cached_writer = "b" if case == "repair" else "a"
    actual_writer = "a" if case == "baseline" else "b"
    return {"connected_to": cached_writer, "current_writer": actual_writer,
            "write_ok": cached_writer == actual_writer}


def telemetry(case):
    missed = {"source": "orders", "interval": "2030-01-01T12:00:00Z", "request": "put-7"}
    events = [{"request": "put-7", "error": "AccessDenied"}]
    if case == "fault":
        events[0]["request"] = "put-8"
    matched = [event["error"] for event in events if event["request"] == missed["request"]]
    return {"misses": 1, "linked_api_error": matched[0] if matched else None,
            "evidence": evidence(missed["source"], missed["interval"], "a1", None)}


def rotation(case):
    # Existing sockets are not fresh authentication probes.
    steps = [("initial", "v1", "v1")]
    if case != "baseline":
        steps += [("pending created", "v1", "v1"), ("set backing", "v1", "v2"),
                  ("pending probe failed; current not advanced", "v1", "v2")]
    if case == "repair":
        steps += [("pause and restore backing", "v1", "v1"),
                  ("evict cache and probe fresh login", "v1", "v1")]
    _, current, database = steps[-1]
    return {"steps": [{"step": step, "current": label, "database": backing,
                       "fresh_current_login": label == backing} for step, label, backing in steps],
            "label": current, "database": database, "new_login": current == database,
            "cached_v1_login": database == "v1"}


def recovery(case):
    inputs = load("recovery")
    design = inputs["designs"]["lean" if case == "fault" else "reserve"]

    def seconds(start, end):
        return int((instant(end) - instant(start)).total_seconds())

    incident = inputs["incident"]
    total = seconds(incident, design["observed"])
    missing = set(inputs["expected_keys"]) - set(design["restored_keys"])
    first = design["next_observed"] if missing or total >= 600 else design["observed"]
    return {"seconds": total, "before_next_interval": 0 <= total < 600,
            "unrecovered_keys": len(missing), "surviving_slots": design["surviving_slots"],
            "unserved_slots": max(0, inputs["demand_slots"] - design["surviving_slots"]),
            "detection_s": seconds(incident, inputs["detected"]),
            "promotion_s": seconds(inputs["detected"], inputs["promoted"]),
            "reconnection_s": seconds(inputs["promoted"], inputs["reconnected"]),
            "replay_s": seconds(inputs["reconnected"], design["replayed"]),
            "reconciliation_s": seconds(design["replayed"], design["observed"]),
            "rpo_gap_s": seconds(design["contiguous_recovery_point"], incident),
            "rto_elapsed_s": seconds(incident, first), "first_fresh_utc": first,
            "observation_utc": design["observed"]}


def hybrid(case):
    cloud = {"10.42.0.0/16": "local", "172.20.0.0/16": "transit"}
    office = {"10.42.0.0/16": "vpn"}
    if case == "fault":
        del cloud["172.20.0.0/16"]
    return {"dns": "10.42.1.20", "forward": lookup("10.42.1.20", office),
            "return": lookup("172.20.4.9", cloud)}


def costs(case):
    from decimal import Decimal
    # Synthetic currency units, not AWS rates.
    hours, gib = 720, 200
    compute = hours * Decimal("0.10") * 2
    storage = 80 * Decimal("0.05")
    transfer = 20 * Decimal("0.03")
    logging = 10 * Decimal("0.20")
    nat_gib = 200 if case == "fault" else 20
    nat = 2 * hours * Decimal("0.04") + nat_gib * Decimal("0.04")
    if case == "repair":
        nat = 2 * hours * Decimal("0.01") + nat_gib * Decimal("0.01")
    return {"nat_or_endpoints": str(nat), "total": str(compute + storage + transfer + logging + nat),
            "traffic_gib": gib, "modeled_path_gib": nat_gib}


MODELS = {
    "AWS01": zones, "AWS02": identity, "AWS03": organization, "AWS04": routes,
    "AWS05": egress, "AWS06": filters, "AWS07": balancing, "AWS08": refresh,
    "AWS09": storage, "AWS10": scheduling, "AWS11": async_work, "AWS12": reconnect,
    "AWS13": messaging, "AWS14": telemetry, "AWS15": rotation, "AWS16": recovery,
    "AWS17": hybrid, "AWS18": costs,
}


def run(chapter, case):
    return MODELS[chapter](case)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chapter", choices=MODELS)
    parser.add_argument("case", choices=("baseline", "fault", "repair"))
    args = parser.parse_args()
    print(json.dumps(run(args.chapter, args.case)))
