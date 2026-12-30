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

Design two-zone private compute, PostgreSQL, encrypted object storage, workload identity, monitoring and backup. Diagnose blind identity, path and permission evidence, verify scoped repairs, then model zone loss under load and secret rotation with rollback.

**Pass criteria** · Submit an architecture diagram, route and permission matrix, cost assumptions and a timed recovery plan. Label simulated findings and list the live tests for effective access and failover.
