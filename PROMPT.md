Implement a complete, independent English course in the current aws-learn repository. Work directly in this checkout. The curriculum below is the scope. Create the lessons, exercises, runnable supporting files, tests and learning site. A curriculum alone, a plan or a collection of links is insufficient.

## Learner and teaching model

I am a Senior Data/Platform Engineer studying SRE. Assume professional experience with Python, SQL, data pipelines and cloud operations, but teach the mechanisms of this discipline from first principles through production trade-offs. Use Python, Bash, SQL and C where suitable. Exclude Go as a learning dependency. An existing tool written in Go is fine. I prefer long, coherent explanations and mixed study. Avoid a gallery of disconnected cards, tiny lessons and unexplained command lists.

## Subject-specific requirements

Assume prior EKS and data-platform experience. Use a single architecture to trace DNS, routes in both directions, temporary role identity, resource policy, encryption permissions and storage operations. Use a two-zone diagram and compare managed alternatives. Create local, credential-free route, identity and recovery exercises with deliberately incomplete models and clear limitations. Separate optional live instructions with prerequisites, estimated cost drivers, least privilege and teardown. Do not create resources, require login, invent costs or infer cloud authorization from a mock. The Terraform course owns IaC mechanics.

## Inspect before editing

1. Confirm the repository and inspect its instructions, status, existing curriculum, docs, tests, website and uncommitted work. Preserve unrelated work and existing stable links. If the directory has an unexpected name, check the project identity before writing. Work solely here. Do not push, publish, change sibling files or use paid services.
2. Read available sibling courses in the same parent directory. Inspect linux/assets/design-system.css, linux/assets/theme.js, linux/05-linux-processes.html, c-learn/lessons/29-file-records.html, k8s-learn/modules/control-loop/linux-and-containers/index.html and sre-learn/assets/shell.html plus its progress behavior. These are references for visual style, teaching depth, labs and navigation. Verify paths against the actual checkout. If unavailable, use the design description below and continue independently. Respect file licenses and attribution.
3. Preserve every module ID, subject, practical outcome and week marker below in CURRICULUM.md. If an existing curriculum differs, reconcile additively and document the mapping. Write a compact plan.md with one row per module, prerequisites, evidence, status and next action. Then begin implementation in this run.

## Reader and content

- Use a static index.html with local assets and durable chapter URLs. Follow the existing Fieldnotes look with warm paper, green links, restrained orange labels, generous spacing, readable serif headings, sans-serif body text, accessible light/dark themes and a mobile contents menu. No CDN, external font dependency or mandatory web server. Use a narrow reading column and horizontal scrolling for wide code and tables.
- Show one clear curriculum, grouped by conceptual progression. Provide Start, Resume, Previous, Next, a week filter or index, and the exact next task. Separate full-course order from the intensive path. The plus-marked topics are fully authored lessons available for later study. Keep one tracker for notes, completion and lab status, with namespaced browser storage, validated JSON import/export and a fallback if storage fails. Never award a live pass for a simulation.
- Treat each ID as a substantial chapter or a clearly anchored section of a coherent chapter. Use one authoring source for each fact and generate navigation and indexes from stable IDs. Keep theory, worked example, exercise, recovery and assessment together. No repeated filler, empty pages, unimplemented buttons or forced external reading.
- Begin with a concrete question and connect the prior result to the new problem. Define terms, explain why the mechanism exists, trace its state changes and boundaries, and show a counterexample that defeats a tempting explanation. Work a numerical or state-transition example completely. Explicitly interpret evidence and distinguish assumptions from observations. Use locally rendered, labeled SVG diagrams when they clarify structure, timing or ownership. Include accessible captions and text equivalents.
- Give each lesson an independently usable lab or focused experiment. Supply exact working directory, prerequisites, inputs, time estimate, prediction, commands, expected output with variable fields explained, one controlled failure, a falsifying observation, repair, verification and scoped cleanup. Provide the files referenced in commands. End with a short transfer problem on changed inputs, a hidden worked answer, an evidence checklist and a clear transition. Use explanatory prose for mechanisms and tables for comparisons.
- Link to the exact relevant sections of sibling repos at the point of use. Provide relative links for side-by-side clones and pinned GitHub fallbacks only when paths, anchors and commits were verified. An absent dependency must not break the local course. Give a short local explanation or fixture and record unresolved links in the authoring tracker. Cite official documentation beside version-sensitive claims. Record tested versions and distinguish illustrative output from an actual run.

## Shared project

Use one ten-minute data delivery service. One opportunity is the pair (source, scheduled UTC interval). A retry retains its key and gains an attempt ID. A good delivery is independently visible and correct strictly before the next interval. The small file contains exactly 101, 102 and 103, one per line in any order. A successful command or HTTP response can still deliver a duplicate or a stale result. File checks alone cannot prove interval freshness. For transactional replay use ten distinct keys with amounts 1 through 10 totaling 55, three identical retries, and an explicit conflicting retry. Keep this separate from the three-record file. Where relevant use a 99.5% objective over 4,320 intervals and explain the 21-versus-22 boundary. Use these conventions where they illuminate the subject. Create local synthetic fixtures so a learner can work without another repository.

## Delivery and verification

- Start with a complete vertical slice of the first substantive chapter, working navigation and one tested failure/recovery exercise. Inspect it, then continue through every module. Maintain plan.md as you work. For a hard execution limit, finish the current coherent unit, label unverified work accurately and record the next exact task. Do not require approval between modules. Never claim unfinished content is complete.
- Add README.md with the shortest path to the first lesson, prerequisites, scope, lab setup and verification. Provide make verify for local, deterministic checks and separate explicit opt-in integration tests. Test curriculum coverage, unique URLs, links and fragments, asset existence, fixtures, negative controls and navigation. Run applicable linters, tests and builds. If a browser is available, verify desktop and mobile, both themes, keyboard navigation, resume, export/import and direct links. Check that changing one answer or fixture makes the relevant test fail.
- Run live labs only against owned, isolated disposable resources. Use fake credentials and synthetic data, bound resource use and timeouts, and clean only lab-created resources. Never prune the host, use shared clusters, expose secrets, change live cloud infrastructure or send real alerts. If a dependency is unavailable, run independent checks and record precisely what was blocked. Distinguish authored, statically checked, simulated and live verified.
- Finish with the paths to open, a coverage table, commands run and outcomes, outstanding gaps and the next lesson. A chapter passes editorial review only if someone can explain the mechanism, predict a changed case, run the exercise and verify recovery without guessing a missing step.

## Authoritative curriculum for this course

# AWS architecture and operations

**aws-learn · Month 2 · 18 modules · Target depth 4/5**

Design a recoverable ingestion service across failure domains and document what needs live verification.

**Prerequisites** · Linux networking, containers, IAM basics and experience reading cloud diagrams.

**Tools** · AWS CLI, IAM and STS, VPC, EKS or ECS, S3, RDS, CloudWatch and Terraform. Use diagrams and local models by default.

Follow module order for the complete course. For the intensive path, complete the numbered weeks first. A plus sign marks further study.

| ID | Week | Topic | Practical outcome |
|---|---|---|---|
| AWS01 | 6 | Regions and Availability Zones | Mark shared dependencies and trace the impact of losing one zone. |
| AWS02 | 6 | IAM and STS | Trace role assumption, temporary credentials and effective permissions to a single object. |
| AWS03 | + | Organizations and accounts | Separate workloads, shared services and audit access. Review organizational guardrails. |
| AWS04 | 6 | VPC design | Allocate CIDRs and subnets. Derive the route taken in each direction. |
| AWS05 | 6 | Internet and private access | Compare Internet Gateway, NAT and VPC endpoint paths and recurring costs. |
| AWS06 | 6 | Traffic filtering | Explain a denied connection using security groups, network ACLs and return traffic. |
| AWS07 | 6 | DNS and balancing | Trace Route 53, load balancer, target health and the application listener. |
| AWS08 | + | EC2 and Auto Scaling | Design an AMI replacement and reason about instance bootstrap and warm-up. |
| AWS09 | 7 | EBS, EFS and S3 | Choose block, shared file or object storage by durability, access scope and recovery needs. |
| AWS10 | 7 | EKS, ECS and Fargate | Compare scheduling, workload identity, networking and operational ownership for the worker. |
| AWS11 | + | Lambda and events | Bound concurrency and define a retry and failure destination for an event consumer. |
| AWS12 | 7 | RDS and Aurora | Distinguish failover, replicas and point-in-time recovery. Define the client reconnection test. |
| AWS13 | + | SQS, SNS, EventBridge and MSK | Select queueing, fan-out, event routing or retained streams by replay and ordering requirements. |
| AWS14 | 7 | CloudWatch and CloudTrail | Correlate a workload metric with an API audit event and record the unanswered questions. |
| AWS15 | 7 | KMS and Secrets Manager | Trace key authorization and design secret rotation with a working rollback. |
| AWS16 | 7 | High availability and recovery | Budget detection, failover, replay and validation against recovery time and data-loss targets. |
| AWS17 | + | Cross-account and hybrid networks | Trace on-premises traffic, DNS and cross-account trust to a private service. |
| AWS18 | 7 | Cost and operation | Estimate idle compute, NAT, storage, transfer and logging costs. Compare two designs. |

## Integrated lab

Design two-zone private compute, PostgreSQL, object storage, workload identity, monitoring and backup. Model a route failure, a denied key and a lost zone.

**Pass criteria** · Submit an architecture diagram, route and permission matrix, cost assumptions and a timed recovery plan. Label simulated findings and list the live tests for effective access and failover.
