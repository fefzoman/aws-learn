"""Offline assessment; inspect the case, predict, then reveal a modeled trace."""
import argparse
import json

if __package__:
    from .delivery import RECORDS, evidence
    from .models import recovery
    from .request_path import load, trace
else:
    from delivery import RECORDS, evidence
    from models import recovery
    from request_path import load, trace


def diagnosis(case, restores=()):
    fixture = load("diagnoses")[case]
    baseline = load("request")[fixture["actor"]]
    request = baseline | fixture["inputs"] | {field: baseline[field] for field in restores}
    return request, fixture["observations"]


def exercise(case):
    requests = load("request")
    if case in {"route", "combined"}:
        requests["reader"]["return_routes"] = diagnosis("03")[0]["return_routes"]
    if case in {"key", "combined"}:
        requests["reader"]["key_access"] = diagnosis("06")[0]["key_access"]
    return verify(requests, "fault" if case == "zone" else "repair")


def verify(requests, recovery_case="repair"):
    writer = trace(requests["writer"])
    reader = trace(requests["reader"]) if writer["allowed"] is True else None
    unrelated = trace(requests["reader"] | {"object_key": "inventory/customers/probe.txt"})
    timeline = recovery(recovery_case)
    read = reader is not None and reader["allowed"] is True and all(
        requests["reader"][field] == requests["writer"][field] for field in ("object_key", "key_id"))
    inputs = load("recovery")
    start, source = inputs["incident"], inputs["source"]
    observation = None
    if read:
        # The observer identifies the retrieved attempt from its object path.
        parts = requests["reader"]["object_key"].split("/")
        if len(parts) == 4 and parts[-1].endswith(".txt"):
            _, observed_source, observed_interval, filename = parts
            observation = {"source": observed_source, "scheduled_utc": observed_interval,
                           "attempt_id": filename.removesuffix(".txt"),
                           "observed_utc": timeline["observation_utc"]}
    result = evidence(source, start, "a1", RECORDS.read_bytes() if read else None, observation)
    return {"writer": writer, "reader": reader, "unrelated_prefix": unrelated, **timeline,
            "delivery": result, "delivery_gate": result["delivery_verdict"] == "pass"
            and timeline["unrecovered_keys"] == 0 and unrelated["allowed"] is False
            and unrelated["trace"][-1]["boundary"] == "object"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=("baseline", "route", "key", "zone", "combined", "repair",
                                         "01", "02", "03", "04", "05", "06", "07"))
    parser.add_argument("--probe", action="store_true", help="reveal the modeled decision trace")
    parser.add_argument("--restore", action="append", default=[], help="restore one named field from baseline")
    parser.add_argument("--verify", action="store_true", help="rerun Put, independent Get and negative read")
    args = parser.parse_args()
    if args.case.isdigit():
        try:
            request, observations = diagnosis(args.case, args.restore)
        except KeyError:
            parser.error("Unknown baseline field")
        if args.verify:
            if args.probe:
                parser.error("--verify already runs the trace and negative read")
            requests = load("request")
            requests[load("diagnoses")[args.case]["actor"]] = request
            result = verify(requests)
        elif args.probe:
            result = trace(request)
        else:
            result = {"request": request, "original_observations": observations}
    else:
        if args.probe or args.restore or args.verify:
            parser.error("Probe options require a numbered case")
        result = exercise(args.case)
    print(json.dumps(result, indent=2))
