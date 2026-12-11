import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import records


def draft(key="R2", topic="restore", **changes):
    row = dict(id=key, topic=topic, time="2026-01-02T10:00:00Z", scope="demo build B", authority="design owner", operation=None,
               decision="Keep the same item on reopen", why="Replay lost identity until IDs were persisted",
               status="verified", next="Check drag recovery", owner="client reviewer", blocked="none",
               gaps="Drag feel untested", acceptance="pending", supersedes=[],
               rule=dict(path="spec.md", locator="RULE-7"),
               proof=[dict(kind="persistence", path="test.txt", locator="case-6", result="pass",
                           observed="case-6 reopen returned the same ID on B")])
    row.update(changes)
    return row


def write_owner(root, name, *rows):
    path = root / name
    with path.open("a", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(records.prepare(root, copy.deepcopy(row)) + "\n")


def cases(root):
    (root / "spec.md").write_bytes(b"RULE-7 Reopen the same item.\n")
    (root / "test.txt").write_bytes(b"case-6 B: reopen returned same ID\n")
    (root / "screen.txt").write_bytes(b"panel: clipped\npanel: fits\n")
    (root / "old.txt").write_bytes(b"case-6 A: lost ID\n")
    old = draft("R1", time="2026-01-01T10:00:00Z", status="open", scope="demo build A",
                why="Reopen failed", next="Store ID", owner="developer",
                proof=[dict(kind="persistence", path="old.txt", locator="case-6", result="fail",
                            observed="A lost ID")])
    write_owner(root, "failure.md", old)
    write_owner(root, "result.md", draft(supersedes=["R1"]))
    for key, verdict, visible in [("U1", "pass", "fits"), ("U2", "fail", "clipped")]:
        write_owner(root, key + ".md", draft(key, "panel", status="open", decision="Review panel",
                    why="Check layout", next="Compare viewports", owner="designer",
                    proof=[dict(kind="visual", path="screen.txt", locator="panel: " + visible,
                                result=verdict, observed="B panel " + visible)]))
    write_owner(root, "queue.md", draft("Q1", "input", status="blocked", owner="input reviewer",
                next="Request disposable client", blocked="Client unavailable", proof=[],
                operation=dict(id="OP-7", owner="lab", outcome="unknown"),
                decision="Defer gesture test", why="No runnable client"))
    return ["failure.md", "result.md", "U1.md", "U2.md", "queue.md"]


def relation_lookup(root, owners, seed):
    _, rows, retired, conflicts = records.index(root, owners)
    edges = {}
    for key, row in rows.items():
        if key in retired:
            continue
        for kind, targets in [("topic", [row["topic"]]), ("supersedes", row["supersedes"]),
                              ("rule", [row["rule"]["locator"]]), ("proof", [p["locator"] for p in row["proof"]])]:
            for target in targets:
                edges.setdefault((kind, target), set()).add(key)
        op = row["operation"]
        if op:
            edges.setdefault(("operation", op["id"]), set()).add(key)
    matches = {key for (_, target), keys in edges.items() if target == seed for key in keys}
    matches.update(row["id"] for row in records.snapshot(root, owners, seed)["rows"])
    return [dict(rows[key], view="conflict" if rows[key]["topic"] in conflicts else "current")
            for key in sorted(matches)[:5]]


def line_lookup(root, owners, seed):
    hits = []
    for name in owners:
        for _, row in records.blocks((root / name).read_bytes()):
            if any(seed.casefold() in line.casefold() for line in json.dumps(row, indent=2).splitlines()):
                hits.append(dict(row, view="unknown"))
    return hits


def trial(root, owners):
    questions = [
        ("acceptance", "restore", lambda hits: [row["acceptance"] for row in hits] == ["pending"]),
        ("spec", "input", lambda hits: [row["rule"]["locator"] for row in hits] == ["RULE-7"]),
        ("conflict", "panel", lambda hits: {(r["view"], r["proof"][0]["result"]) for r in hits}
         == {("conflict", "pass"), ("conflict", "fail")}),
        ("closure", "R1", lambda hits: [(r["why"], r["proof"][0]["locator"]) for r in hits]
         == [("Replay lost identity until IDs were persisted", "case-6")]),
        ("owner", "input", lambda hits: [(r["owner"], r["blocked"]) for r in hits]
         == [("input reviewer", "Client unavailable")]),
        ("recovery", "OP-7", lambda hits: [r["operation"] for r in hits]
         == [dict(id="OP-7", owner="lab", outcome="unknown")]),
        ("missing", "payment", lambda hits: not hits),
        ("alias", "reopen", lambda hits: [r["id"] for r in hits] == ["R2"]),
    ]
    return {label: {question: grade(lookup(root, owners, seed)) for question, seed, grade in questions}
            for label, lookup in [("direct", lambda root, names, q: records.snapshot(root, names, q)["rows"]),
                                  ("relations", relation_lookup), ("grep", line_lookup)]}


class RecordTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.owners = cases(self.root)

    def cli(self, *args, stdin="", code=0):
        result = subprocess.run([sys.executable, "-B", records.__file__, *args], cwd=self.root,
                                encoding="utf-8", capture_output=True, input=stdin)
        self.assertEqual(result.returncode, code, result.stderr)
        return result.stdout

    def test_separate_writer_reader_and_freshness(self):
        block = self.cli("prepare", stdin=json.dumps(draft()))
        (self.root / "task.md").write_text("# Review\n" + block, encoding="utf-8")
        view = self.cli("read", "task.md")
        row = json.loads(view)["rows"][0]
        self.assertEqual((row["owner"], row["acceptance"], row["origin"]["line"]), ("client reviewer", "pending", 2))
        self.cli("check", "task.md", stdin=view)
        self.cli("check", "task.md", stdin=view.replace("pending", "accepted"), code=2)
        (self.root / "task.md").write_text(block, encoding="utf-8")
        self.cli("check", "task.md", stdin=view, code=2)
        (self.root / "test.txt").write_bytes(b"case-6 now fails")
        self.cli("read", "task.md", code=2)
        self.cli("check", "task.md", stdin=view, code=2)

    def test_retired_evidence_and_conflicts(self):
        (self.root / "old.txt").unlink()
        view = json.loads(self.cli("read", *self.owners, "--history", code=3))
        self.assertEqual(view["conflicts"], ["panel"])
        self.assertEqual(view["rows"][-1]["view"], "historical-unchecked")
        for key in ["U1", "U2"]:
            limited = records.snapshot(self.root, self.owners, key, 1)
            self.assertEqual(limited["rows"][0]["view"], "conflict")
        self.assertEqual(records.snapshot(self.root, self.owners, "absent")["matches"], 0)

    def test_explicit_reconciliation(self):
        write_owner(self.root, "result.md", draft("U3", "panel", time="2026-01-03T00:00:00Z",
                    supersedes=["U1", "U2"], status="open", proof=[], next="Measure both"))
        self.assertFalse(records.snapshot(self.root, self.owners)["conflicts"])

    def test_validation(self):
        for changes in [dict(time="yesterday"), dict(status="green"), dict(operation=dict(id="X", owner="lab", outcome="unknown")), dict(acceptance="accepted"),
                        dict(status="blocked"), dict(proof=[]), dict(extra=True),
                        dict(rule=dict(path="spec.md", locator="RULE-17"))]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                records.prepare(self.root, draft(**changes))
        with self.assertRaises(ValueError):
            records.decode('{"a":1,"a":2}')
        with self.assertRaises(ValueError):
            records.snapshot(self.root, self.owners, limit=11)

    def test_contradictory_proof_and_boundaries(self):
        item = draft(status="open")
        item["proof"].append(dict(item["proof"][0], result="fail"))
        with self.assertRaises(ValueError):
            records.prepare(self.root, item)
        item.update(status="conflict", blocked="Conflicting results")
        write_owner(self.root, "one.md", item)
        self.assertEqual(records.snapshot(self.root, ["one.md"])["conflicts"], ["restore"])
        item = draft(acceptance="accepted")
        item["proof"][0]["kind"] = "visual"
        with self.assertRaises(ValueError):
            records.prepare(self.root, item)
        item["proof"].append(dict(item["proof"][0], kind="acceptance"))
        self.assertTrue(records.prepare(self.root, item))

    def test_untrusted_paths(self):
        for name in ["../spec.md", "C:/spec.md", "spec.md:stream", "/tmp/spec", "a\\b", "//host", "NUL"]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                records.load(self.root, name)

    def test_symlink(self):
        link = self.root / "link"
        target = self.root / "folder"
        target.mkdir()
        (target / "spec.md").write_bytes(b"RULE-7")
        try:
            link.symlink_to(target, target_is_directory=True)
        except OSError:
            if sys.platform != "win32":
                raise
            subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)],
                           capture_output=True, check=True)
        with self.assertRaises(ValueError):
            records.load(self.root, "link/spec.md")

    def test_lineage_and_format(self):
        for keys in [["missing"], ["Q1"], ["R2"], ["R1", "R1"]]:
            with self.subTest(keys=keys), self.assertRaises(ValueError):
                name = "extra.md"
                (self.root / name).write_bytes(b"")
                write_owner(self.root, name, draft("R3", supersedes=keys))
                records.index(self.root, [*self.owners, name])
        write_owner(self.root, "result.md", draft())
        with self.assertRaises(ValueError):
            records.index(self.root, self.owners)
        for raw in [b"```ymas-record-v1\n{}", b"```ymas-record-v2\n{}\n```"]:
            with self.assertRaises(ValueError):
                list(records.blocks(raw))

    def test_matched_lookup(self):
        results = trial(self.root, self.owners)
        for mode, scores in results.items():
            if mode != "grep":
                self.assertTrue(all(scores.values()), (mode, scores))
            else:
                self.assertTrue(scores["missing"] and scores["recovery"])
                self.assertFalse(scores["alias"])
        (self.root / "spec.md").write_bytes(b"RULE-7 New policy")
        with self.assertRaises(ValueError):
            trial(self.root, self.owners)
        with self.assertRaises(ValueError):
            relation_lookup(self.root, self.owners, "input")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory).resolve()
        print(json.dumps(trial(root, cases(root)), indent=2))
