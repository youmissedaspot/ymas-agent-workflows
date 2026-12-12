import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import records
from test_records import cases, draft, trial, write_owner


class IntegrityTest(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name).resolve()
        self.names = cases(self.root)

    def cli(self, *args, stdin="", code=0):
        r = subprocess.run([sys.executable, "-B", records.__file__, *args], cwd=self.root,
                           encoding="utf-8", input=stdin, capture_output=True)
        self.assertEqual(r.returncode, code, r.stderr)
        return r.stdout

    def read(self, *args, code=0):
        view = self.cli("read", "a.md", *args, code=code)
        self.cli("check", "a.md", *args, code=code, stdin=view)
        return json.loads(view)

    def replace(self, *items):
        (self.root / "a.md").write_bytes(b"")
        write_owner(self.root, "a.md", *items)

    def test_ambiguous_markers_stop(self):
        first = records.prepare(self.root, draft())
        second = records.prepare(self.root, draft("Q2", status="paused", blocked="Review"))
        for prefix in ["- ", "1. ", "   * ", "> - ", "- [ ] ", "<!--\n"]:
            with self.subTest(prefix=prefix):
                end = "\n-->" if prefix == "<!--\n" else ""
                (self.root / "a.md").write_text(first + "\n" + prefix + second + end, encoding="utf-8")
                self.cli("read", "a.md", code=2)

    def test_real_heading_only(self):
        item = draft(rule=dict(path="spec.md", locator="## Result"))
        for content in ["### Result", "## Result history", "See ## Result", "<!--\n## Result\n-->",
                        "```markdown\n## Result\n```", "## Result\n## Result", "- ```\n  ## Result\n  ```"]:
            (self.root / "spec.md").write_text(content, encoding="utf-8")
            with self.subTest(content=content), self.assertRaises(ValueError):
                records.prepare(self.root, copy.deepcopy(item))
        (self.root / "spec.md").write_bytes(b"## Result\n")
        self.replace(item)
        self.read()

    def test_proposed_replacement_preserves_pause(self):
        old = draft("R1", status="paused", blocked="Await direction")
        later = draft("R2", status="proposed", time="2026-02-01T00:00:00Z", supersedes=["R1"], proof=[])
        self.replace(old, later)
        self.cli("read", "a.md", "--query", "absent", code=2)
        self.replace(old)
        self.assertEqual(self.read("--query", "absent", code=3)["stops"][0]["id"], "R1")

    def test_proposal_cannot_reconcile_competing_owners(self):
        self.replace(draft("A1"), draft("A2"))
        self.assertEqual(self.read("--limit", "1", code=3)["conflicts"], ["restore"])
        write_owner(self.root, "a.md", draft("A3", status="proposed", proof=[], supersedes=["A1", "A2"],
                                              time="2026-01-05T00:00:00Z"))
        self.cli("read", "a.md", code=2)

    def test_grader_requires_a_passing_current_result(self):
        for change in ["failed", "unreviewed", "missing", "wrong build", "wrong artifact", "reopened"]:
            row = draft(supersedes=["R1"])
            if change == "wrong build":
                row["scope"] = "build A"
            elif change == "wrong artifact":
                row["proof"][0]["path"] = "old.txt"
            else:
                row["status"] = "open"
                if change == "missing":
                    row["proof"] = []
                elif change != "reopened":
                    row["proof"][0]["result"] = "fail" if change == "failed" else change
            (self.root / "result.md").write_bytes(b"")
            write_owner(self.root, "result.md", row)
            with self.subTest(change=change):
                for scores in trial(self.root, self.names).values():
                    self.assertFalse(scores["closure"])

    def test_grader_rejects_changed_proof_even_with_same_labels(self):
        (self.root / "test.txt").write_bytes(b"case-6 B: wrong item\n")
        (self.root / "result.md").write_bytes(b"")
        write_owner(self.root, "result.md", draft(supersedes=["R1"]))
        for scores in trial(self.root, self.names).values():
            self.assertFalse(scores["closure"])

    def operation(self, number, previous, outcome):
        row = draft("P" + str(number), time=f"2026-01-03T10:{number:02}:00Z",
                    operation=dict(id="PRINT-1", owner="lab", outcome=outcome),
                    status="blocked", blocked="Inspect queue", supersedes=previous, proof=[])
        if outcome in ("confirmed", "failed"):
            filename = row["id"] + ".json"
            receipt = dict(type="ymas-operation-v1", event=row["id"], topic=row["topic"], scope=row["scope"],
                           operation=row["operation"], resolves=previous, resolved_by="lab", observation="Inspected queue")
            (self.root / filename).write_text(json.dumps(receipt), encoding="utf-8")
            row.update(status="open", blocked="none", proof=[dict(kind="operation", result="pass",
                       observed="Inspected queue", path=filename, locator=row["id"])])
        return row

    def test_closed_operation_and_branches(self):
        initial = self.operation(1, [], "pending")
        done = self.operation(2, ["P1"], "confirmed")
        self.replace(initial, done, self.operation(3, ["P1", "P2"], "pending"))
        self.cli("read", "a.md", code=2)
        other = self.operation(3, ["P1"], "unknown")
        self.replace(initial, done, other)
        self.assertTrue(self.read(code=3)["conflicts"])
        merge = draft("P4", time="2026-01-04T00:00:00Z", supersedes=["P2", "P3"])
        self.replace(initial, done, other, merge)
        self.assertFalse(self.read()["stops"])
        self.replace(initial, done, other, self.operation(4, ["P2", "P3"], "pending"))
        self.cli("read", "a.md", code=2)
        self.replace(initial, done, self.operation(3, ["P1"], "confirmed"))
        self.cli("read", "a.md", code=2)

    def vote(self, number, verdict, previous, reaccepts=None, **changes):
        key = "V" + str(number)
        row = draft(key, build="A", acceptance=verdict, scope="build A", supersedes=previous,
                    time=f"2026-01-04T09:{number:02}:00Z", status="open", proof=[], **changes)
        if reaccepts:
            row["reaccepts"] = reaccepts
        if verdict in ("accepted", "rejected"):
            source = dict(row["rule"], sha256=records.digest((self.root / "spec.md").read_bytes()))
            receipt = dict(type="ymas-human-decision-v2", event=key, topic=row["topic"], build=row["build"],
                           scope=row["scope"], human="Reviewer A", authority=row["authority"], verdict=verdict,
                           time=row["time"], supersedes=row["supersedes"],
                           decision=row["decision"], why=row["why"], rule=source, reaccepts=reaccepts or [])
            (self.root / (key + ".json")).write_text(json.dumps(receipt), encoding="utf-8")
            row["proof"].append(dict(kind="acceptance", result="pass" if verdict == "accepted" else "fail",
                                     observed="Decision recorded", path=key + ".json", locator=key))
        return row

    def test_decision_binds_meaning_and_clause(self):
        row = self.vote(1, "accepted", [])
        block = self.cli("prepare", stdin=json.dumps(row))
        (self.root / "a.md").write_text(block, encoding="utf-8")
        current = self.read()
        self.assertEqual(current["rows"][0]["acceptance"], "accepted")
        for field in ("decision", "why", "authority", "build", "scope"):
            changed = dict(row)
            changed[field] += "X"
            self.cli("prepare", stdin=json.dumps(changed), code=2)
        (self.root / "a.md").write_text(block.replace(row["decision"], "Changed"), encoding="utf-8")
        self.cli("read", "a.md", code=2)
        (self.root / "spec.md").write_bytes(b"RULE-7 Select another item.\n")
        self.cli("prepare", stdin=json.dumps(row), code=2)
        path = self.root / "V1.json"
        receipt = json.loads(path.read_text())
        receipt["rule"]["sha256"] = records.digest((self.root / "spec.md").read_bytes())
        for changes in [dict(human="TBD"), dict(human="<reviewer>"), dict(type="ymas-human-decision-v1")]:
            path.write_text(json.dumps(dict(receipt, **changes)), encoding="utf-8")
            self.cli("prepare", stdin=json.dumps(row), code=2)

    def test_rollback_and_explicit_reacceptance(self):
        rows = [self.vote(1, "accepted", []), self.vote(2, "rejected", ["V1"])]
        self.replace(*rows)
        self.assertEqual(self.read(code=3)["stops"][0]["id"], "V2")
        other = dict(self.vote(3, "pending", ["V2"]), build="B", scope="build B")
        self.replace(*rows, other)
        self.assertFalse(self.read()["stops"])
        back = self.vote(4, "pending", ["V3"])
        back.update(status="closed", proof=draft()["proof"])
        self.replace(*rows, other, back)
        blocked = self.read("--query", "absent", "--limit", "1", code=3)
        self.assertEqual(blocked["stops"][0]["rejections"], ["V2"])
        for changes in [dict(scope="build A "), dict(build="C"), dict(authority="other")]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.replace(*rows, other, dict(back, **changes))
                records.snapshot(self.root, ["a.md"])
        for reaccepts in [[], ["V1"], ["V2", "V3"]]:
            self.replace(*rows, other, back, self.vote(5, "accepted", ["V4"], reaccepts))
            self.cli("read", "a.md", code=2)
        good = self.vote(5, "accepted", ["V4"], ["V2"])
        self.replace(*rows, other, back, good)
        self.assertFalse(self.read()["stops"])
        second = self.vote(6, "rejected", ["V4"])
        joint = self.vote(7, "pending", ["V5", "V6"])
        self.replace(*rows, other, back, good, second, joint)
        self.assertEqual(self.read(code=3)["stops"][0]["rejections"], ["V6"])
        self.replace(*rows, other, back, good, second, joint, self.vote(8, "accepted", ["V7"], ["V6"]))
        self.assertFalse(self.read()["stops"])

    def test_long_inheritance_and_case_collisions(self):
        rows = [self.operation(1, [], "pending")]
        for i in range(2, 116):
            next_row = self.operation(i, ["P" + str(i - 1)], "denied" if i >= 80 else "unknown")
            next_row["time"] = f"2026-01-04T10:{i // 60:02}:{i % 60:02}Z"
            rows.append(next_row)
        self.replace(*rows)
        self.assertEqual(self.read("--query", "P1", "--limit", "1", code=3)["stops"][0]["operation"]["outcome"], "denied")
        for row in [draft("r2"), draft("T3", "Restore")]:
            self.replace(draft(), row)
            self.cli("read", "a.md", code=2)

    def test_exact_snapshot_and_pin(self):
        self.replace(draft())
        digest = hashlib.sha256(Path(records.__file__).read_bytes()).hexdigest()
        view = self.read("--expect-reader-sha256", digest)
        self.assertEqual((view["format"], view["reader_sha256"]), ("ymas-view-v3", digest))
        self.cli("read", "a.md", "--expect-reader-sha256", "a" * 64, code=2)
        for change in [dict(format="ymas-view-v2"), dict(reader_sha256="0" * 64)]:
            self.cli("check", "a.md", stdin=json.dumps(dict(view, **change)), code=2)

    def test_independent_reader_verifier(self):
        package = Path(records.__file__).resolve().parents[1]
        path = self.root / "scripts/records.py"
        path.parent.mkdir()
        raw = Path(records.__file__).read_bytes()
        path.write_bytes(raw)
        manifest = self.root / "plugin.json"
        manifest.write_bytes((package / "plugin.json").read_bytes())
        pin = hashlib.sha256(raw).hexdigest()

        def verify(expected):
            r = subprocess.run([sys.executable, "-B", str(package / "scripts/check_receipt.py"), "reader",
                                "--package", str(self.root), "--sha256", pin], cwd=self.root, capture_output=True)
            self.assertEqual(r.returncode, expected, r.stderr)
            if not expected:
                self.assertEqual(json.loads(r.stdout)["reader_sha256"], pin)

        verify(0)
        path.write_bytes(b"another revision\n")
        verify(2)
        path.write_bytes(raw)
        manifest.write_text(json.dumps(dict(json.loads(manifest.read_bytes()), version="0.6.0")), encoding="utf-8")
        verify(2)

    def test_guide_pin_and_legacy_human_receipt(self):
        package = Path(records.__file__).resolve().parents[1]
        guide = (package / "docs/workflows/shared_records.md").read_text(encoding="utf-8")
        pin = hashlib.sha256(Path(records.__file__).read_bytes()).hexdigest()
        self.assertIn("reader --package PACKAGE --sha256 " + pin, guide)
        row = self.vote(1, "accepted", [])
        row.pop("build")
        old = dict(type="ymas-human-decision-v1", event=row["id"], topic=row["topic"],
                   scope=row["scope"], authority=row["authority"], human="Reviewer A", verdict="accepted")
        raw = json.dumps(old).encode()
        (self.root / "V1.json").write_bytes(raw)
        row["proof"][0]["sha256"] = records.digest(raw)
        row["rule"]["sha256"] = records.digest((self.root / "spec.md").read_bytes())
        (self.root / "a.md").write_text(records.MARKER + "\n" + json.dumps(row) + "\n```\n", encoding="utf-8")
        self.cli("read", "a.md", code=2)

    def test_scoped_withdrawal_and_stale_handoff(self):
        self.replace(self.vote(1, "accepted", []))
        view = self.cli("read", "a.md")
        write_owner(self.root, "b.md", self.vote(2, "rejected", ["V1"]))
        self.cli("check", "a.md", stdin=view)
        self.cli("check", "a.md", "b.md", stdin=view, code=2)
        current = self.cli("read", "a.md", "b.md", "--query", "absent", code=3)
        self.assertEqual(json.loads(current)["stops"][0]["rejections"], ["V2"])
        self.cli("check", "a.md", "b.md", "--query", "absent", stdin=current, code=3)

    def test_conflicting_denial_cannot_be_discarded(self):
        pending = self.operation(1, [], "pending")
        confirmed = self.operation(2, ["P1"], "confirmed")
        denial = self.operation(3, ["P1"], "denied")
        self.replace(pending, confirmed, denial)
        self.assertEqual(self.read("--query", "P2", code=3)["stops"][0]["id"], "P3")
        merge = draft("P4", time="2026-01-04T00:00:00Z", supersedes=["P2", "P3"])
        self.replace(pending, confirmed, denial, merge)
        self.cli("read", "a.md", code=2)
