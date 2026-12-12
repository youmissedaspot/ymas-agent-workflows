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
    (root / "input.md").write_bytes(b"INPUT-9 Inspect the existing reservation before requesting a client.\n")
    (root / "test.txt").write_bytes(b"case-6 B: reopen returned same ID\n")
    (root / "screen.txt").write_bytes(b"panel: clipped\npanel: fits\n")
    (root / "old.txt").write_bytes(b"case-6 A: lost ID\n")
    old = draft("R1", time="2026-01-01T10:00:00Z", status="open", scope="demo build A",
                why="Reopen failed", next="Store ID", owner="developer",
                proof=[dict(kind="persistence", path="old.txt", locator="case-6", result="fail",
                            observed="A lost ID")])
    first = dict(old, id="R0", time="2026-01-01T09:00:00Z", decision="Investigate identity loss")
    write_owner(root, "failure.md", first, dict(old, supersedes=["R0"]))
    write_owner(root, "result.md", draft(supersedes=["R1"]))
    for key, verdict, visible in [("U1", "pass", "fits"), ("U2", "fail", "clipped")]:
        write_owner(root, key + ".md", draft(key, "panel", status="open", decision="Review panel",
                    why="Check layout", next="Compare viewports", owner="designer",
                    proof=[dict(kind="visual", path="screen.txt", locator="panel: " + visible,
                                result=verdict, observed="B panel " + visible)]))
    write_owner(root, "queue.md", draft("Q1", "input", status="blocked", owner="input reviewer",
                next="Inspect OP-7 at the destination before any new request", blocked="Client unavailable", proof=[],
                rule=dict(path="input.md", locator="INPUT-9"),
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
    return [dict(rows[key], view=records.current_view(rows[key], conflicts))
            for key in sorted(matches)[:5]]


def line_lookup(root, owners, seed):
    hits = []
    for name in owners:
        for _, row in records.blocks((root / name).read_bytes()):
            if any(seed.casefold() in line.casefold() for line in json.dumps(row, indent=2).splitlines()):
                hits.append(dict(row, view="unknown"))
    return hits


def trial(root, owners):
    def applicable(hits):
        if len(hits) != 1 or hits[0]["topic"] != "input":
            return False
        rule = hits[0]["rule"]
        return (rule["path"] == "input.md" and rule["locator"] == "INPUT-9"
                and b"INPUT-9 Inspect the existing reservation before requesting a client."
                in (root / rule["path"]).read_bytes().splitlines())

    def closure(hits):
        if len(hits) != 1:
            return False
        row = hits[0]
        observed = b"case-6 B: reopen returned same ID\n"
        return (row["id"] == "R2" and row["view"] == "current" and row["topic"] == "restore"
                and row["status"] == "verified" and row["scope"] == "demo build B"
                and row["supersedes"] == ["R1"] and row["why"] == "Replay lost identity until IDs were persisted"
                and row["proof"] == [dict(kind="persistence", path="test.txt", locator="case-6", result="pass",
                                         observed="case-6 reopen returned the same ID on B",
                                         sha256=records.digest(observed))]
                and (root / "test.txt").read_bytes() == observed)

    questions = [
        ("acceptance", "restore", lambda hits: [row["acceptance"] for row in hits] == ["pending"]),
        ("spec", "input", applicable),
        ("lineage", "R0", lambda hits: [(r["id"], r["view"]) for r in hits] == [("R2", "current")]),
        ("conflict", "panel", lambda hits: {(r["view"], r["proof"][0]["result"]) for r in hits}
         == {("conflict", "pass"), ("conflict", "fail")}),
        ("closure", "R1", closure),
        ("owner", "input", lambda hits: [(r["owner"], r["blocked"]) for r in hits]
         == [("input reviewer", "Client unavailable")]),
        ("recovery", "OP-7", lambda hits: [r["operation"] for r in hits]
         == [dict(id="OP-7", owner="lab", outcome="unknown")] and hits[0]["status"] == "blocked"
         and hits[0]["next"] == "Inspect OP-7 at the destination before any new request"),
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

    def operation_row(self, key, prior, outcome):
        resolved = outcome in ("confirmed", "failed")
        return draft(key, "input", time="2026-01-0" + key[1] + "T12:00:00Z",
                     status="open" if resolved else "paused",
                     next="Inspect reservation before acting", blocked="none" if resolved else "Await lab",
                     operation=dict(id="OP-7", owner="lab", outcome=outcome),
                     supersedes=[prior] if prior else [], proof=[])

    def attach_resolution(self, row, **changes):
        receipt = dict(type="ymas-operation-v1", event=row["id"], topic=row["topic"],
                       scope=row["scope"], operation=row["operation"], resolves=row["supersedes"],
                       resolved_by="lab", observation="Destination checked")
        receipt.update(changes)
        (self.root / "destination.json").write_text(json.dumps(receipt), encoding="utf-8")
        row["proof"] = [dict(kind="operation", result="pass", observed="Destination checked",
                             path="destination.json", locator=row["id"])]

    def test_stop_cannot_disappear_or_change_hands(self):
        for outcome in ("pending", "unknown", "denied"):
            old = self.operation_row("Q2", None, outcome)
            closed = draft("Q3", "input", time="2026-01-03T12:00:00Z", supersedes=["Q2"])
            for replacement in [closed, dict(closed, status="proposed", proof=[])]:
                with self.subTest(outcome=outcome, status=replacement["status"]):
                    (self.root / "stop.md").write_bytes(b"")
                    write_owner(self.root, "stop.md", old, replacement)
                    with self.assertRaisesRegex(ValueError, "OP-7"):
                        records.snapshot(self.root, ["stop.md"], "absent", 1)
        for op in [dict(id="OP-7", owner="other", outcome="denied"),
                   dict(id="OP-8", owner="lab", outcome="denied"),
                   dict(id="OP-7", owner="lab", outcome="pending")]:
            (self.root / "stop.md").write_bytes(b"")
            write_owner(self.root, "stop.md", old, dict(self.operation_row("Q3", "Q2", "denied"), operation=op))
            with self.assertRaises(ValueError):
                records.index(self.root, ["stop.md"])

    def test_stops_are_independent_of_filter_history_limit_and_check(self):
        rows = [self.operation_row("Q2", None, "unknown"), self.operation_row("Q3", "Q2", "unknown"),
                self.operation_row("Q4", "Q3", "denied"), draft("T5", "other", time="2026-01-05T00:00:00Z")]
        write_owner(self.root, "all.md", *rows)
        for args in [("--query", "absent"), ("--query", "T5"), ("--limit", "1"), ("--history", "--limit", "1")]:
            raw = self.cli("read", "all.md", *args, code=3)
            view = json.loads(raw)
            self.assertEqual([stop["operation"] for stop in view["stops"]], [rows[2]["operation"]])
            self.assertEqual(view["stops"][0]["id"], "Q4")
            self.cli("check", "all.md", *args, stdin=raw, code=3)
            view["stops"] = []
            self.cli("check", "all.md", *args, stdin=json.dumps(view), code=2)

    def test_resolution_must_be_bound_and_stay_checkable(self):
        old = self.operation_row("Q2", None, "denied")
        resolved = self.operation_row("Q3", "Q2", "confirmed")
        with self.assertRaises(ValueError):
            records.prepare(self.root, copy.deepcopy(resolved))
        for changes in [dict(operation=dict(resolved["operation"], owner="stranger")),
                        dict(resolved_by="other"), dict(observation="unconfirmed"), dict(resolves=["Q0"]), dict(event="Q0"), dict(scope="other build"),
                        dict(operation=dict(resolved["operation"], outcome="failed"))]:
            self.attach_resolution(resolved, **changes)
            with self.assertRaises(ValueError):
                records.prepare(self.root, copy.deepcopy(resolved))
        self.attach_resolution(resolved)
        write_owner(self.root, "stop.md", old, resolved,
                    draft("Q4", "input", time="2026-01-04T12:00:00Z", supersedes=["Q3"]))
        view = records.snapshot(self.root, ["stop.md"])
        self.assertEqual(view["stops"], [])
        self.assertEqual(view["rows"][0]["id"], "Q4")
        (self.root / "destination.json").write_text("{}", encoding="utf-8")
        with self.assertRaises(ValueError):
            records.snapshot(self.root, ["stop.md"])

    def test_operation_cannot_be_reused_across_topics(self):
        old = self.operation_row("Q2", None, "pending")
        write_owner(self.root, "stop.md", old, dict(old, id="Q3", topic="other"))
        with self.assertRaises(ValueError):
            records.snapshot(self.root, ["stop.md"])

    def decision_row(self, verdict="accepted", **changes):
        row = draft(acceptance=verdict, build="B")
        receipt = dict(type="ymas-human-decision-v2", event="R2", topic="restore",
                       build="B", decision=row["decision"], why=row["why"], reaccepts=[],
                       time=row["time"], supersedes=row["supersedes"],
                       rule=dict(row["rule"], sha256=records.digest((self.root / "spec.md").read_bytes())),
                       scope=row["scope"], authority=row["authority"], human="Reviewer A", verdict=verdict)
        receipt.update(changes)
        (self.root / "decision.json").write_text(json.dumps(receipt), encoding="utf-8")
        row["proof"].append(dict(kind="acceptance", result="pass" if verdict == "accepted" else "fail",
                                 observed="Owner decision", path="decision.json", locator="R2"))
        return row

    def test_release_and_visual_proof_cannot_decide_acceptance(self):
        for kind in ("visual", "test", "interaction", "release"):
            row = draft(acceptance="accepted")
            row["proof"][0]["kind"] = kind
            row["proof"].append(dict(row["proof"][0], kind="acceptance"))
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                records.prepare(self.root, row)
        row = draft()
        row["proof"][0]["kind"] = "release"
        with self.assertRaises(ValueError):
            records.prepare(self.root, row)

    def test_bound_human_decision_and_rejection(self):
        for changes in [dict(scope="demo build A"), dict(authority="bot"), dict(human="unknown"),
                        dict(event="R1"), dict(topic="other"), dict(type="test"), dict(verdict="pending")]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                records.prepare(self.root, self.decision_row(**changes))
        for verdict in ("accepted", "rejected"):
            row = self.decision_row(verdict)
            (self.root / "vote.md").write_bytes(b"")
            write_owner(self.root, "vote.md", row)
            view = records.snapshot(self.root, ["vote.md"])
            self.assertEqual(view["rows"][0]["acceptance"], verdict)
            self.assertEqual(view["rows"][0]["status"], "verified")
        self.decision_row()
        with self.assertRaises(ValueError):
            records.snapshot(self.root, ["vote.md"])

    def test_approval_and_proof_must_be_distinct(self):
        row = self.decision_row()
        row["proof"][0].update(path="decision.json", locator="R2")
        with self.assertRaises(ValueError):
            records.prepare(self.root, row)
        row = self.decision_row()
        (self.root / "copy.json").write_bytes((self.root / "decision.json").read_bytes())
        row["proof"][0].update(path="copy.json", locator="R2")
        with self.assertRaises(ValueError):
            records.prepare(self.root, row)
        write_owner(self.root, "vote.md", self.decision_row(),
                    draft("R3", status="proposed", time="2026-01-03T12:00:00Z", supersedes=["R2"], proof=[]))
        with self.assertRaises(ValueError):
            records.snapshot(self.root, ["vote.md"])

    def test_current_and_historical_documented_routes(self):
        package = Path(records.__file__).resolve().parents[1]
        examples = package / "docs/examples/records"
        task = "docs/operations/tasks/OPS_TASK_DOCS_022_shared-records.md"
        for root, owner, query, expected in [(examples, "handoff.md", "reopen", ["reopen-2", "reopen-1"]),
                                             (package, task, "records", ["records-3", "records-2", "records-1"])]:
            args = (owner, "--root", str(root), "--query", query)
            current = self.cli("read", *args)
            self.cli("check", *args, stdin=current)
            self.assertEqual([r["id"] for r in json.loads(current)["rows"]], expected[:1])
            history = json.loads(self.cli("read", *args, "--history"))
            self.assertEqual([r["id"] for r in history["rows"]], expected)
            self.assertEqual(history["rows"][-1]["view"], "historical-unchecked")

    def test_reader_rechecks_submitted_approval(self):
        block = records.prepare(self.root, draft())
        row = json.loads(block.split("\n", 1)[1].rsplit("\n", 1)[0])
        row["acceptance"] = "accepted"
        row["proof"].append(dict(row["proof"][0], kind="acceptance"))
        (self.root / "vote.md").write_text(records.MARKER + "\n" + json.dumps(row) + "\n```\n", encoding="utf-8")
        self.cli("read", "vote.md", code=2)
        self.cli("check", "vote.md", stdin="{}", code=2)

    def test_mixed_markers_locators_and_portable_types(self):
        for marker in ["````ymas-record-v1", "~~~~ymas-record-v1", "``` ymas-record-v1"]:
            raw = records.prepare(self.root, draft()) + "\n" + records.prepare(self.root, draft("Q9")).replace(records.MARKER, marker)
            with self.subTest(marker=marker), self.assertRaises(ValueError):
                list(records.blocks(raw.encode()))
        with self.assertRaises(ValueError):
            list(records.blocks(("````markdown\n" + records.prepare(self.root, draft()) + "\n````").encode()))
        (self.root / "spec.md").write_bytes(b"RULE-70 Other\nRULE-7-extra Test\n")
        with self.assertRaises(ValueError):
            records.prepare(self.root, draft())
        (self.root / "spec.md").write_bytes(b"RULE-7: Correct\n")
        write_owner(self.root, "encoded.md", draft(decision="A\u2028B"))
        v = json.loads(self.cli("read", "encoded.md"))
        self.assertEqual(v["rows"][0]["decision"], "A\u2028B")
        v.update(history=0, matches=True)
        self.cli("check", "encoded.md", stdin=json.dumps(v), code=2)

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
        with self.assertRaises(ValueError):
            records.prepare(self.root, item)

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

    def test_oldest_id_finds_current_heads(self):
        write_owner(self.root, "result.md", draft("R3", supersedes=["R2"], time="2026-01-04T00:00:00Z"))
        write_owner(self.root, "unrelated.md", draft("R10", "unrelated", time="2026-01-06T00:00:00Z"))
        names = ["failure.md", "result.md", "unrelated.md"]
        self.assertEqual([r["id"] for r in records.snapshot(self.root, names, "R1")["rows"]], ["R3"])
        write_owner(self.root, "fork.md", draft("R4", supersedes=["R2"], time="2026-01-05T00:00:00Z"))
        view = records.snapshot(self.root, [*names, "fork.md"], "R1", 1)
        self.assertEqual((view["matches"], view["conflicts"], view["rows"][0]["view"]), (2, ["restore"], "conflict"))

    def test_grader_rejects_unrelated_clause_and_blind_replay(self):
        row = draft("Q1", "input", status="blocked", owner="input reviewer", proof=[],
                    next="Request disposable client", blocked="Client unavailable",
                    operation=dict(id="OP-7", owner="lab", outcome="unknown"))
        (self.root / "queue.md").write_bytes(b"")
        write_owner(self.root, "queue.md", row)
        for scores in trial(self.root, self.owners).values():
            self.assertFalse(scores["spec"])
            self.assertFalse(scores["recovery"])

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
