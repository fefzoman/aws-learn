"""Three isolated failure drills and their combined delivery gate."""
import argparse
import json

from models import recovery, routes


def exercise(case):
    path = routes("fault" if case in {"route", "combined"} else "repair")
    # This fixture assumes a valid session, allowed Put and GenerateDataKey.
    # One missing Decrypt grant stops the independent reader.
    key = {"put": True, "reader_decrypt": case not in {"key", "combined"}}
    timeline = recovery("fault" if case in {"zone", "combined"} else "repair")
    good = (path["return"] == "local" and key["reader_decrypt"]
            and timeline["before_next_interval"] and timeline["unrecovered_keys"] == 0)
    return {"return_route": path["return"], **key, **timeline, "delivery_gate": good}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=("baseline", "route", "key", "zone", "combined", "repair"))
    print(json.dumps(exercise(parser.parse_args().case)))
