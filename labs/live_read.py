"""Opt-in smoke test of one pre-existing SSE-KMS object; no cloud writes."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owned-disposable", action="store_true", required=True)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--account", required=True)
    parser.add_argument("--region", required=True)
    parser.add_argument("--bucket", required=True)
    parser.add_argument("--key", required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9]{12}", args.account) or not args.key.startswith("aws-learn-lab/"):
        parser.error("Supply a 12-digit owner account and a key under aws-learn-lab/")
    env = dict(os.environ, AWS_PAGER="", AWS_MAX_ATTEMPTS="1")
    aws = ["aws", "--profile", args.profile, "--region", args.region, "--output", "json",
           "--no-cli-pager", "--cli-connect-timeout", "5", "--cli-read-timeout", "10"]

    def call(*command):
        return json.loads(subprocess.run(aws + list(command), check=True, capture_output=True,
                                         timeout=20, env=env).stdout)

    fixture = Path(__file__).with_name("records.txt").read_bytes()
    byte_range = f"0-{len(fixture) - 1}"
    with TemporaryDirectory(prefix="aws-learn-read-") as directory:
        output = Path(directory) / "result"
        try:
            if call("sts", "get-caller-identity")["Account"] != args.account:
                parser.exit(1, "Wrong caller account; no object request sent.\n")
            result = call("s3api", "get-object", "--expected-bucket-owner", args.account,
                          "--bucket", args.bucket, "--key", args.key,
                          "--range", "bytes=" + byte_range, str(output))
        except (OSError, ValueError, KeyError, subprocess.SubprocessError):
            parser.exit(1, "AWS request failed; check profile, owner, authorization and timeout.\n")
        if (result.get("ServerSideEncryption") != "aws:kms"
                or result.get("ContentRange") != f"bytes {byte_range}/{len(fixture)}"
                or output.read_bytes() != fixture):
            parser.exit(1, "Expected the exact fixture bytes and SSE-KMS metadata.\n")
    print("Live read succeeded for the pre-seeded fixture only; no freshness or failover claim.")


if __name__ == "__main__":
    main()
