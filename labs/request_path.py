"""Ordered teaching trace for one same-account SSE-KMS object operation."""
import json
from ipaddress import IPv4Address, IPv4Network
from pathlib import Path

CASES = Path(__file__).with_name("cases")


def load(name):
    return json.loads((CASES / (name + ".json")).read_text())


def lookup(address, routes):
    matches = [(network.prefixlen, target) for prefix, target in routes.items()
               if IPv4Address(address) in (network := IPv4Network(prefix))]
    return max(matches)[1] if matches else "no route"


def trace(request):
    events = []

    def check(boundary, ok, evidence):
        events.append({"boundary": boundary, "verdict": "pass" if ok else "deny",
                       "evidence": evidence})
        return ok

    def evaluate():
        request_fields = {"caller", "trusted_caller", "issued_at", "expires_at", "now", "action",
                          "object_key", "endpoint", "approved_endpoint", "source_ip", "endpoint_ip",
                          "forward_routes", "return_routes", "endpoint_actions", "identity_action", "identity_prefixes",
                          "bucket_denied_prefixes", "key_id", "key_access"}
        action = request["action"]
        kms_action = {"s3:PutObject": "kms:GenerateDataKey", "s3:GetObject": "kms:Decrypt"}[action]
        if set(request) != request_fields:
            raise ValueError()
        for field in ("caller", "trusted_caller", "object_key", "endpoint",
                      "approved_endpoint", "key_id", "source_ip", "endpoint_ip", "identity_action"):
            if not isinstance(request[field], str) or not request[field]:
                raise ValueError()
        for field in ("forward_routes", "return_routes"):
            table = request[field]
            if not isinstance(table, dict) or not all(value in ("local", "blackhole") for value in table.values()):
                raise ValueError()
        for field in ("endpoint_actions", "identity_prefixes", "bucket_denied_prefixes"):
            if not isinstance(request[field], list) or not all(isinstance(x, str) for x in request[field]):
                raise ValueError()
        for field in ("issued_at", "expires_at", "now"):
            if type(request[field]) is not int:
                raise ValueError()
        access = request["key_access"]
        if (not isinstance(access, dict) or set(access) != {"key_id", "actions"}
                or not isinstance(access["key_id"], str) or not isinstance(access["actions"], list)
                or not all(isinstance(x, str) for x in access["actions"])):
            raise ValueError()
        caller = request["caller"]
        issued = request["issued_at"]
        expires = request["expires_at"]
        now = request["now"]
        if not check("trust", caller == request["trusted_caller"], {"caller": caller}):
            return False
        if not check("issuance", issued <= now and issued < expires, {"issued_at": issued}):
            return False
        forward = lookup(request["endpoint_ip"], request["forward_routes"])
        reverse = lookup(request["source_ip"], request["return_routes"])
        if not check("transport", forward == reverse == "local", {"forward": forward, "return": reverse}):
            return False
        if not check("session", now < expires, {"now": now, "expires_at": expires}):
            return False
        endpoint = request["endpoint"]
        if not check("endpoint", action in request["endpoint_actions"], {"endpoint": endpoint, "action": action}):
            return False
        key = request["object_key"]
        identity = action == request["identity_action"] and any(
            key.startswith(p) for p in request["identity_prefixes"])
        veto = endpoint != request["approved_endpoint"] or any(
            key.startswith(p) for p in request["bucket_denied_prefixes"])
        if not check("object", identity and not veto, {"key": key, "identity_allow": identity, "bucket_deny": veto}):
            return False
        return check("key", request["key_id"] == access["key_id"] and kms_action in access["actions"],
                     {"key_id": request["key_id"], "action": kms_action})

    try:
        allowed = evaluate()
    except (KeyError, ValueError, TypeError):
        events.append({"boundary": "model", "verdict": "unknown", "evidence": "unsupported case shape or value"})
        allowed = None
    return {"allowed": allowed, "trace": events}
