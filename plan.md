# AWS upgrade verification ledger

Start with [AWS01](index.html#AWS01). The intensive route uses AWS01, 02, 04–07 in
Week 6, then AWS09, 10, 12, 14–16, 18 in Week 7. The full route retains all 18.
Use the same request worksheet in Week 6 and append ledger, independent
delivery and recovery evidence in Week 7. All verification below is local.

| ID | Mechanism | Authored path | Changed case | Reusable evidence | Verification |
|---|---|---|---|---|---|
| AWS01 | AZ dependencies/capacity | [lesson](chapters/AWS01.html) | B survives but only A owns egress | Surviving slots and B dependency probes | CLI; dependency extension on paper |
| AWS02 | Trust, STS, service authorization | [lesson](chapters/AWS02.html) | Wrong caller and session expiry | Ordered trace, object and first stop | CLI and per-field tests |
| AWS03 | Account guardrails | [lesson](chapters/AWS03.html) | Workload log delete vs archive custody | Same action and actor under changed ceiling | CLI; archive extension on paper |
| AWS04 | Directional longest prefix | [lesson](chapters/AWS04.html) | Default cannot override reply blackhole | Both table selections | CLI and structured return-path test |
| AWS05 | Gateway vs interface path | [lesson](chapters/AWS05.html) | NAT loss; private DNS changes endpoint address | S3 path and failed external control | CLI; interface trace fixture |
| AWS06 | Stateful SG vs stateless ACL | [lesson](chapters/AWS06.html) | Earlier deny overrides ephemeral-port allow | Reverse tuple and first matching rule | CLI; ordered rule extension on paper |
| AWS07 | DNS, ALB and target | [lesson](chapters/AWS07.html) | Correct frontend, wrong probe port | DNS/target contrast and tickets 01–03 | CLI and blind-case tests |
| AWS08 | Bootstrap, warm-up and drain | [lesson](chapters/AWS08.html) | Functional evidence arrives after warm-up | Ready count and safe retirement | CLI; canary timeline on paper |
| AWS09 | Publication and byte contract | [lesson](chapters/AWS09.html) | Valid bytes from wrong attempt | Body verdict apart from delivery verdict | CLI and byte/time tests |
| AWS10 | Workload vs node ownership | [lesson](chapters/AWS10.html) | Pod IP exhaustion in B | Caller, IP and placement constraint | CLI; ENI/caller exercise |
| AWS11 | Event age and concurrency | [lesson](chapters/AWS11.html) | Last batch exceeds 180 s age cap | Slot budget and idempotent retry | CLI; burst timing on paper |
| AWS12 | Failover and ambiguous commit | [lesson](chapters/AWS12.html) | Commit reply lost during promotion | Ten keys, 55, three retries, one conflict | CLI and SQLite tests |
| AWS13 | Queue visibility vs stream offsets | [lesson](chapters/AWS13.html) | Redelivery at +31 s before commit | Durable effect and replay position | CLI; visibility example on paper |
| AWS14 | Audit/metric evidence join | [lesson](chapters/AWS14.html) | Miss without matching request ID | Unknown link and versioned witness | CLI and exchange tests |
| AWS15 | Key scope and secret rollback | [lesson](chapters/AWS15.html) | Writer valid, reader denied; version mismatch | Scoped decrypt, negative read, fresh login | Layered trace and rollback tests |
| AWS16 | RTO, RPO and freshness | [lesson](chapters/AWS16.html) | Incomplete lean recovery at deadline | Stage deltas, lost coverage and first fresh UTC | Timestamp and zone gate tests |
| AWS17 | Forwarded DNS and propagation | [lesson](chapters/AWS17.html) | DNS works but reply route missing | Account owners, routes and separate auth | CLI; ownership exercise on paper |
| AWS18 | Fixed/marginal cost | [lesson](chapters/AWS18.html) | Break-even moves with transfer/retention | Priced alternatives and exclusions | CLI; threshold worked numerically |

## Cross-course and assessment checks

- Installed Terraform fragments are lowercase tf09 and tf14; installed
  Observability and Distributed Systems fragments are uppercase OBS17 and
  DS21. The installed legacy-named C checkout supplies lesson 29's exact
  record-contract fragment; a disposable fixture exercises the standard
  c-learn clone path. No sibling is required to build.
- The [blind cases](index.html#blind-cases) use ordered offline gates and a
  separate answer key. The [runbook](index.html#timed-runbook) uses supplied UTC
  timestamps and illustrative costs. No live AWS, actual cryptography,
  latency, pricing or failover is inferred from these fixtures.
- Rerun make build then make verify. Browser commands are in README.
  Backups use the original v1 schema; the route preference lives separately
  in browser storage. The native file chooser is not required to run the
  backup compatibility tests.

## Final local run

- make build, make verify and git diff --check passed. The suite ran 16 Python
  tests (including the 54 model CLI cases) and four Node tracker tests.
  Ticket 07 stopped at transport, then at key after only the route repair;
  the full repair passed with the unrelated prefix still denied at object.
- Chrome desktop (1440 px) and mobile (390 px): 260 of 262 course checks
  passed. The two failures were the same absent optional c-learn clone link,
  once per viewport. The workbench passed all 64 checks. The browser test covered mode changes,
  Resume across page loads, Next/Previous links, theme, mobile menu and
  keyboard focus. The tracker test double covered v1 backup import.
