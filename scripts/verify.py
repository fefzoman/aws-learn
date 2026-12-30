"""Deterministic navigation, fixture, model and recovery checks."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.parse import unquote, urlsplit

from build import ROOT, course

sys.path.insert(0, str(ROOT))
from labs import live_read
from labs.models import MODELS, run, storage
from labs.replay import replay


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = Counter()
        self.links = []
        self.modules = []
        self.turns = []
        self.intensive = []
        self.in_intensive = False
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "div" and values.get("id") == "intensive-contents":
            self.in_intensive = True
        if self.in_intensive and tag == "a":
            self.intensive.append(values["href"])
        if ident := values.get("id"):
            self.ids[ident] += 1
        if tag == "article" and "data-week" in values:
            self.modules.append((values["id"], values["data-week"]))
        if "data-next" in values:
            self.turns.append(values["href"])
        for key in ("href", "src"):
            if values.get(key):
                self.links.append((values[key], "data-sibling" in values))

    def handle_endtag(self, tag):
        if tag == "div":
            self.in_intensive = False


class Site(unittest.TestCase):
    def test_coverage_and_navigation(self):
        rows = course()
        ids = [f"AWS{i:02}" for i in range(1, 19)]
        self.assertEqual([row[0] for row in rows], ids)
        self.assertEqual(list(MODELS), ids)
        self.assertEqual(sorted(path.stem for path in (ROOT / "chapters").glob("AWS*.html")), ids)
        self.assertEqual("".join(row[1] for row in rows), "66+6666+77+7+777+7")
        page = Page(ROOT / "index.html")
        self.assertEqual(page.modules, [row[:2] for row in rows])
        intensive = sorted((row for row in rows if row[1] != "+"), key=lambda row: row[1])
        self.assertEqual(page.intensive, ["#" + row[0] for row in intensive])
        self.assertEqual(page.turns, ["#" + item for item in ids[1:] + ["integrated"]])
        for chapter in ids:
            self.assertIn(chapter.lower() + "-lab", page.ids)
            self.assertIn((f"#{chapter}", False), page.links)
        self.assertIn(("#AWS01", False), page.links)
        self.assertIn(("#tracker", False), page.links)

    def test_links_assets_and_unique_fragments(self):
        for source in (ROOT / "index.html", ROOT / "cost-workbench.html"):
            page = Page(source)
            self.assertFalse([ident for ident, count in page.ids.items() if count != 1])
            for link, optional in page.links:
                url = urlsplit(link)
                if url.scheme or url.netloc:
                    continue
                path = source.parent / unquote(url.path) if url.path else source
                with self.subTest(source=source.name, link=link):
                    if optional and not path.is_file():
                        continue
                    self.assertTrue(path.is_file())
                    if url.fragment:
                        ids = page.ids if path == source else Page(path).ids
                        self.assertIn(unquote(url.fragment), ids)


    def test_standard_c_clone_url(self):
        link = "../c-learn/lessons/29-file-records.html#record-contract"
        self.assertIn((link, True), Page(ROOT / "index.html").links)
        reference = ROOT.parent / "c-learn/lessons/29-file-records.html"
        if not reference.is_file():
            reference = ROOT.parent / "C-lern/lessons/29-file-records.html"
        if not reference.is_file():
            return  # The optional sibling is not needed to build.
        with TemporaryDirectory() as directory:
            base = Path(directory) / "aws-learn"
            base.mkdir()
            url = urlsplit(link)
            target = base / url.path
            target.parent.mkdir(parents=True)
            target.write_bytes(reference.read_bytes())
            self.assertIn(url.fragment, Page(target).ids)


class Experiments(unittest.TestCase):
    def test_all_cases_via_cli(self):
        # Independent expected values in the order baseline, fault, repair.
        expected = {
            "AWS01": ("unserved", (0, 4, 0)),
            "AWS02": ("put_object", (True, False, True)),
            "AWS03": ("delete_allowed", (True, False, False)),
            "AWS04": ("return", ("local", "blackhole", "local")),
            "AWS05": ("s3", ("nat-a", "blackhole", "s3-gateway")),
            "AWS06": ("acl_reply", ("allow", "deny", "allow")),
            "AWS07": ("healthy_targets", (["a", "b"], ["b"], ["a", "b"])),
            "AWS08": ("retire_old", (True, False, True)),
            "AWS09": ("valid", (True, False, True)),
            "AWS10": ("pending", (0, 1, 0)),
            "AWS11": ("failure_destination_after_exhaustion", (0, 4, 0)),
            "AWS12": ("write_ok", (True, False, True)),
            "AWS13": ("replayed", (["k2", "k3"], [], ["k2", "k3"])),
            "AWS14": ("linked_api_error", ("AccessDenied", None, "AccessDenied")),
            "AWS15": ("new_login", (True, False, True)),
            "AWS16": ("before_next_interval", (True, False, True)),
            "AWS17": ("return", ("transit", "no route", "transit")),
            "AWS18": ("total", ("209.00", "216.20", "165.20")),
        }
        cases = ("baseline", "fault", "repair")
        for chapter, (field, values) in expected.items():
            for case, value in zip(cases, values):
                with self.subTest(chapter=chapter, case=case):
                    self.assertEqual(self.cli("models.py", chapter, case)[field], value)

    @staticmethod
    def cli(script, *args):
        import json
        result = subprocess.run([sys.executable, str(ROOT / "labs" / script), *args],
                                capture_output=True, check=True, text=True, timeout=5)
        return json.loads(result.stdout)

    def test_independent_gates(self):
        self.assertEqual(run("AWS01", "fault"), {"up": ["b"], "accepted": 8, "unserved": 4})
        self.assertEqual(run("AWS04", "fault")["forward"], "local")
        self.assertEqual(run("AWS05", "repair")["external"], "blackhole")
        self.assertEqual(run("AWS06", "fault")["stateful_sg_reply"], "allow")
        self.assertEqual(run("AWS07", "fault")["dns_answers"], 2)
        self.assertFalse(run("AWS09", "baseline")["freshness_proved"])
        self.assertEqual(run("AWS11", "repair")["queued"], 8)
        self.assertEqual(run("AWS16", "fault")["seconds"], 600)
        self.assertEqual(4320 * 5 // 1000, 21)

    def test_mutated_fixture_does_not_pass(self):
        self.assertTrue(storage("baseline")["valid"])
        with TemporaryDirectory() as directory:
            fixture = Path(directory) / "records.txt"
            for raw, valid in [(b"101\n102\n103", True), (b"101\n102\n102\n", False),
                               (b"101\n102\n103\n\n", False), (b"101\r\n102\r\n103\r\n", False)]:
                fixture.write_bytes(raw)
                self.assertEqual(storage("baseline", fixture)["valid"], valid)

    def test_live_smoke_refuses_wrong_account_before_object_call(self):
        args = ["live_read.py", "--owned-disposable", "--profile", "fake-test-profile",
                "--account", "111111111111", "--region", "us-east-2",
                "--bucket", "not-a-real-target", "--key", "aws-learn-lab/fixture.txt"]
        response = subprocess.CompletedProcess([], 0, b'{"Account":"222222222222"}')
        with patch.object(sys, "argv", args), patch("sys.stderr"), \
                patch.object(live_read.subprocess, "run", return_value=response) as call:
            with self.assertRaises(SystemExit) as error:
                live_read.main()
        self.assertEqual(error.exception.code, 1)
        call.assert_called_once()
        self.assertEqual(call.call_args.args[0][-2:], ["sts", "get-caller-identity"])

    def test_layered_repair_cli(self):
        self.assertEqual(self.cli("capstone.py", "07", "--probe")["trace"][-1]["boundary"], "transport")
        repair = ("--restore", "return_routes")
        still_denied = self.cli("capstone.py", "07", "--probe", *repair)
        self.assertFalse(still_denied["allowed"])
        self.assertEqual(still_denied["trace"][-1]["boundary"], "key")
        verified = self.cli("capstone.py", "07", "--verify", *repair, "--restore", "key_access")
        self.assertTrue(verified["delivery_gate"])
        self.assertEqual(verified["unrelated_prefix"]["trace"][-1]["boundary"], "object")

    def test_replay_and_capstone(self):
        self.assertEqual(replay(), {"keys": 10, "total": 55, "identical_retries": 3, "conflicts": []})
        self.assertEqual(self.cli("replay.py", "--conflict"),
                         {"keys": 10, "total": 55, "identical_retries": 3, "conflicts": ["source-1@2030-01-01T12:00:00Z"]})
        for case in ("baseline", "route", "key", "zone", "combined", "repair"):
            with self.subTest(case=case):
                self.assertEqual(self.cli("capstone.py", case)["delivery_gate"], case in {"baseline", "repair"})
        self.assertTrue(self.cli("capstone.py", "key")["writer"]["allowed"])
        self.assertFalse(self.cli("capstone.py", "key")["reader"]["allowed"])


if __name__ == "__main__":
    unittest.main()
