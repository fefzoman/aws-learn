"""Assemble the portable one-file reading path from stable curriculum IDs."""
import argparse
from html import escape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def course():
    return [tuple(map(str.strip, match)) for match in re.findall(
        r"^\| (AWS\d\d) \| ([67+]) \| ([^|]+) \| ([^|]+) \|$",
        (ROOT / "CURRICULUM.md").read_text(), re.M)]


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
