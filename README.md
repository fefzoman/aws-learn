# AWS architecture and operations

[Start AWS01](index.html#AWS01). In a checked-out copy, open `index.html` in a browser; no server, CDN, account or sibling checkout is needed.

Bring Linux networking, containers, IAM basics and experience with cloud diagrams. The local exercises use Python 3.10+ and only its standard library. From the checkout root:

```sh
python3 labs/models.py AWS01 baseline
python3 labs/models.py AWS01 fault
python3 labs/models.py AWS01 repair
make verify
```

Use `make build` after editing the curriculum, chapter fragments or shell. Node is used for syntax checks, not the labs. See [plan.md](plan.md) for acceptance and versions. Select **Intensive** in Contents to use the numbered weeks for Next, Resume and the next task. Checkpoints name the excerpt, experiment and evidence to keep. Full mode includes the + lessons. Terraform implementation is covered elsewhere.

For the offline assessment, inspect a numbered ticket, predict its boundary,
then run the probe and compare your evidence to the separate key:

```sh
python3 labs/capstone.py 07
python3 labs/capstone.py 07 --probe
```

See the [integrated assessment](index.html#blind-cases) for scoped repair and
read-back, the [timed runbook](index.html#timed-runbook), and the
[delivery exchange example](labs/cases/delivery-v1.json). The JSON verdict is
not the [raw fixture](labs/records.txt).

The models make no AWS calls and do not verify AWS policy, timing, availability or prices. See the [integrated assessment](index.html#integrated) for the separate opt-in live verification protocol. Never run it on shared or production infrastructure.

## Opt-in AWS read

This is a separate integration smoke test, not called by `make verify`. Read the
[prerequisites and cost/teardown protocol](index.html#live) first. In an owned
disposable test account, have the operator pre-seed an SSE-KMS object with the
exact bytes from [labs/records.txt](labs/records.txt) under `aws-learn-lab/`.
Configure an explicit AWS CLI v2 profile with temporary credentials for an
independent reader (**same account as the bucket**). Grant only Get on that
object and Decrypt on the intended key through the intended S3 path. Use real
values only when authorized:

```sh
python3 labs/live_read.py --owned-disposable --profile YOUR_TEST_PROFILE \
  --account YOUR_12_DIGIT_TEST_ACCOUNT --region YOUR_TEST_REGION \
  --bucket YOUR_DISPOSABLE_BUCKET --key aws-learn-lab/fixture.txt
```

This may incur a small number of request, KMS and transfer charges; there are no
cloud writes. It checks the caller and expected bucket owner and deletes only
its own temporary download. Use a small pre-seeded fixture; do not target unknown
content. This smoke does not test a deny, client reconnection, freshness, the
cryptographic key identity, route selection or failover.

## Author checks

`make verify` checks generated navigation, links and fragments, all modeled
cases, transactional replay, fixture mutations, tracker behavior and JavaScript
syntax. Its Node tests use the built-in test runner (Node 22 recommended).

With the optional HTML Compose skill and a local Chrome installation, run:

```sh
node "$HTML_COMPOSE/scripts/verify.mjs" index.html --cases scripts/browser-cases.json
node "$HTML_COMPOSE/scripts/verify.mjs" cost-workbench.html --cases scripts/workbench-cases.json
```

`HTML_COMPOSE` is the installed skill directory. The cost workbench HTML is
checked in so readers do not need that tool. To regenerate it after changing the
workbench fragment or model:

```sh
python3 "$HTML_COMPOSE/scripts/build.py" chapters/cost-workbench.html cost-workbench.html \
  --title 'AWS18 · Networking cost workbench' --calculator chapters/cost-workbench.json \
  --cases scripts/workbench-cases.json --require-objects --verify
```
