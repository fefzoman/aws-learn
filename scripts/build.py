"""Build the offline HTML reader from the ordered lesson metadata and HTML fragments."""
import argparse
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def course():
    # Stable ID, intensive week (+ for optional study), title, practical outcome.
    return [
        ('AWS01', '6', 'Regions and Availability Zones',
         'Mark shared dependencies and trace the impact of losing one zone.'),
        ('AWS02', '6', 'IAM and STS',
         'Trace role assumption, temporary credentials and effective permissions to a single object.'),
        ('AWS03', '+', 'Organizations and accounts',
         'Separate workloads, shared services and audit access. Review organizational guardrails.'),
        ('AWS04', '6', 'VPC design',
         'Allocate CIDRs and subnets. Derive the route taken in each direction.'),
        ('AWS05', '6', 'Internet and private access',
         'Compare Internet Gateway, NAT and VPC endpoint paths and recurring costs.'),
        ('AWS06', '6', 'Traffic filtering',
         'Explain a denied connection using security groups, network ACLs and return traffic.'),
        ('AWS07', '6', 'DNS and balancing',
         'Trace Route 53, load balancer, target health and the application listener.'),
        ('AWS08', '+', 'EC2 and Auto Scaling',
         'Design an AMI replacement and reason about instance bootstrap and warm-up.'),
        ('AWS09', '7', 'EBS, EFS and S3',
         'Choose block, shared file or object storage by durability, access scope and recovery needs.'),
        ('AWS10', '7', 'EKS, ECS and Fargate',
         'Compare scheduling, workload identity, networking and operational ownership for the worker.'),
        ('AWS11', '+', 'Lambda and events',
         'Bound concurrency and define a retry and failure destination for an event consumer.'),
        ('AWS12', '7', 'RDS and Aurora',
         'Distinguish failover, replicas and point-in-time recovery. Define the client reconnection test.'),
        ('AWS13', '+', 'SQS, SNS, EventBridge and MSK',
         'Select queueing, fan-out, event routing or retained streams by replay and ordering requirements.'),
        ('AWS14', '7', 'CloudWatch and CloudTrail',
         'Correlate a workload metric with an API audit event and record the unanswered questions.'),
        ('AWS15', '7', 'KMS and Secrets Manager',
         'Trace key authorization and design secret rotation with a working rollback.'),
        ('AWS16', '7', 'High availability and recovery',
         'Budget detection, failover, replay and validation against recovery time and data-loss targets.'),
        ('AWS17', '+', 'Cross-account and hybrid networks',
         'Trace on-premises traffic, DNS and cross-account trust to a private service.'),
        ('AWS18', '7', 'Cost and operation',
         'Estimate idle compute, NAT, storage, transfer and logging costs. Compare two designs.'),
    ]


def contents_list(rows):
    return "<ol>" + "".join(
        f'<li data-week="{week}"><a href="#{key}">{key} · {escape(title)}</a> <small>({week})</small></li>'
        for key, week, title, _ in rows
    ) + "</ol>"


def render():
    rows = course()
    contents = []
    for group, subset in (("Boundaries and request paths", rows[:7]),
                          ("Compute, data and delivery", rows[7:13]),
                          ("Operations, recovery and cost", rows[13:])):
        contents.append(f"<h3>{group}</h3>{contents_list(subset)}")
    intensive = sorted((row for row in rows if row[1] != "+"), key=lambda row: row[1])
    pages = []
    for index, (key, week, title, outcome) in enumerate(rows):
        previous = rows[index-1][0] if index else "home"
        upcoming = rows[index+1][0] if index+1 < len(rows) else "integrated"
        fragment = (ROOT / "chapters" / f"{key}.html").read_text()
        pages.append(f'<article id="{key}" data-week="{week}" data-title="{escape(title, quote=True)}">'
                     f'<p class="eyebrow">{key} · {"Further study" if week == "+" else "Week " + week}</p>'
                     f'{fragment}<p><strong>Outcome:</strong> {escape(outcome)}</p>'
                     f'<nav class="turn" aria-label="{key} navigation"><a href="#{previous}" data-prev>← Previous</a>'
                     f'<a href="#{upcoming}" data-next>Next →</a><a href="#contents">Contents</a><a href="#tracker" data-track="{key}">Record evidence</a>'
                     '</nav></article>')
    shell = (ROOT / "assets/shell.html").read_text()
    capstone = ROOT / "chapters/integrated.html"
    return (shell.replace("<!--CONTENTS-->", "\n".join(contents))
            .replace("<!--INTENSIVE-->", contents_list(intensive))
            .replace("<!--CHAPTERS-->", "\n".join(pages))
            .replace("<!--INTEGRATED-->", capstone.read_text()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    output = ROOT / "index.html"
    page = render()
    if args.check:
        if not output.exists() or output.read_text() != page:
            parser.exit(1, "index.html is stale: run make build\n")
    else:
        output.write_text(page)
