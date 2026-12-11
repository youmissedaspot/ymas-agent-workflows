import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path, PureWindowsPath
import re
import sys


MARKER = "```ymas-record-v1"
MAX_FILE = 2 * 1024 * 1024
MAX_ITEMS = 128
KEY = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}")
FIELDS = "id topic time scope authority status decision why next owner blocked gaps acceptance operation supersedes rule proof".split()
UNRESOLVED = {"unknown", "pending", "denied"}
KINDS = {"operation", "test", "visual", "interaction", "persistence", "release", "acceptance", "review"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON key")
    return obj


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def load(root, name):
    require(isinstance(name, str) and 0 < len(name) <= 256, "invalid path")
    path = root
    for part in name.split("/"):
        require(part and part not in (".", "..") and not part.endswith((" ", "."))
                and not re.search(r'[\\:*?"<>|\x00-\x1f]', part)
                and not PureWindowsPath(part).is_reserved(), "unsafe path")
        path = path / part
        require(not path.is_symlink() and not path.is_junction(), "linked path")
    require(path.resolve(strict=True).is_relative_to(root) and path.is_file(), "bad source")
    with path.open("rb") as stream:
        raw = stream.read(MAX_FILE + 1)
    require(len(raw) <= MAX_FILE, "oversized source")
    return raw


def shape(obj, fields):
    require(type(obj) is dict and set(obj) == set(fields), "wrong fields, expected " + " ".join(fields))


def words(value):
    require(isinstance(value, str) and value.strip() and len(value) <= 600, "invalid text")


def validate(item, draft=False):
    shape(item, FIELDS)
    for key in FIELDS[:-4]:
        words(item[key])
    for key in ("topic", "id"):
        require(KEY.fullmatch(item[key]), "invalid " + key)
    require(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", item["time"]), "expected UTC seconds")
    dt.datetime.fromisoformat(item["time"])
    require(item["status"] in ("open", "blocked", "paused", "proposed", "verified", "closed", "conflict"), "status")
    require(item["acceptance"] in ("pending", "accepted", "rejected", "unasked"), "acceptance")
    if item["status"] in ("blocked", "conflict"):
        require(item["blocked"] != "none", "missing blocker")
    op = item["operation"]
    if op is not None:
        shape(op, ["id", "owner", "outcome"])
        for value in op.values():
            words(value)
        require(KEY.fullmatch(op["id"]) and op["outcome"] in ("pending", "unknown", "confirmed", "failed", "denied"), "operation")
        identified(op["owner"])
        if op["outcome"] in UNRESOLVED:
            require(item["status"] in ("blocked", "paused", "conflict") and item["blocked"] != "none", "unresolved operation")
    previous = item["supersedes"]
    require(type(previous) is list and len(previous) <= 16
            and all(isinstance(s, str) and KEY.fullmatch(s) for s in previous)
            and len(set(previous)) == len(previous), "invalid predecessors")
    proof = item["proof"]
    require(type(proof) is list and len(proof) <= 8, "invalid proof array")
    for i, ref in enumerate([item["rule"], *proof]):
        fields = ["path", "locator"]
        if i:
            fields.extend(["kind", "result", "observed"])
        if not draft:
            fields.append("sha256")
        shape(ref, fields)
        for key in fields:
            words(ref[key])
        if not draft:
            require(re.fullmatch("[0-9a-f]{64}", ref["sha256"]), "invalid sha256")
        if i:
            require(ref["kind"] in KINDS and ref["result"] in ("pass", "fail", "unreviewed"), "proof type")
    checks = {}
    for p in proof:
        key = (p["kind"], p["locator"])
        checks.setdefault(key, set()).add(p["result"])
    if any({"pass", "fail"} <= results for results in checks.values()):
        require(item["status"] == "conflict", "opposing observations")
    resolutions = [p["result"] for p in proof if p["kind"] == "operation"]
    terminal = op and op["outcome"] not in UNRESOLVED
    require(resolutions == (["pass"] if terminal else []), "operation needs its own destination receipt")
    require(not terminal or previous, "operation resolution needs a predecessor")
    verdicts = [p["result"] for p in proof if p["kind"] == "acceptance"]
    expected = {"accepted": ["pass"], "rejected": ["fail"]}.get(item["acceptance"], [])
    require(verdicts == expected, "human decision needs its own matching receipt")
    if item["status"] in ("verified", "closed"):
        technical = [p["result"] for p in proof if p["kind"] not in ("acceptance", "operation", "release")]
        require(item["blocked"] == "none" and "pass" in technical and "fail" not in technical, "unsupported closure")
    if not draft:
        distinct_receipts(item)


def source(root, ref):
    require(ref["path"].lower().endswith((".md", ".txt", ".json", ".log", ".csv")), "unsupported source type")
    raw = load(root, ref["path"])
    locator = ref["locator"]
    before = r"(?<![\w.-])" if locator[0].isalnum() else ""
    after = r"(?![\w-]|\.\w)" if locator[-1].isalnum() else ""
    require(re.search(before + re.escape(locator) + after, raw.decode("utf-8-sig")),
            "missing locator in " + ref["path"])
    return digest(raw)


def identified(value):
    words(value)
    require(value.strip().casefold() not in {"unknown", "pending", "none", "unasked", "n/a", "?", "unverified"},
            "missing identity or scope")


def receipt(root, item, ref):
    require(ref["path"].endswith(".json") and ref["locator"] == item["id"], "wrong receipt source")
    raw = load(root, ref["path"])
    value = decode(raw.decode("utf-8-sig"))
    common = dict(event=item["id"], topic=item["topic"], scope=item["scope"])
    identified(item["scope"])
    if ref["kind"] == "acceptance":
        require(isinstance(value, dict), "missing human decision")
        identified(value.get("human"))
        identified(item["authority"])
        expected = dict(common, type="ymas-human-decision-v1", human=value["human"],
                        authority=item["authority"], verdict=item["acceptance"])
    else:
        op = item["operation"]
        identified(op["owner"])
        identified(ref["observed"])
        expected = dict(common, type="ymas-operation-v1", operation=op, resolves=item["supersedes"],
                        resolved_by=op["owner"], observation=ref["observed"])
    require(value == expected, "receipt does not match " + item["id"])
    return digest(raw)


def distinct_receipts(item):
    refs = [item["rule"], *item["proof"]]
    for ref in item["proof"]:
        if ref["kind"] in ("acceptance", "operation"):
            require(all(other is ref or (other["path"] != ref["path"] and other["sha256"] != ref["sha256"])
                        for other in refs), "decision or resolution must use distinct evidence")


def fingerprint(root, item, ref):
    if ref.get("kind") in ("operation", "acceptance"):
        return receipt(root, item, ref)
    return source(root, ref)


def validate_transitions(records):
    operations = set()
    outcomes = {}
    for row in sorted(records.values(), key=lambda item: item["time"]):
        op = row["operation"]
        inherits = False
        for key in row["supersedes"]:
            prior = records[key]
            if prior["acceptance"] in ("accepted", "rejected"):
                require(row["status"] != "proposed", "proposal cannot replace a human decision")
                if row["scope"] == prior["scope"]:
                    require(row["acceptance"] in ("accepted", "rejected"), "missing updated decision for same scope")
            previous = prior["operation"]
            if previous and previous["outcome"] in UNRESOLVED:
                require(op and op["id"] == previous["id"] and op["owner"] == previous["owner"]
                        and row["scope"] == prior["scope"], "carry or resolve operation " + previous["id"])
                if previous["outcome"] == "denied":
                    require(op["outcome"] not in ("pending", "unknown"), "denial lost " + op["id"])
                inherits = True
        if op:
            key = op["id"]
            require(key not in operations or inherits, "operation reused " + key)
            if op["outcome"] not in UNRESOLVED:
                require(inherits, "no matching outstanding operation " + key)
                require(outcomes.setdefault(key, op["outcome"]) == op["outcome"], "contradictory resolution " + key)
            operations.add(key)


def prepare(root, item):
    validate(item, draft=True)
    for ref in [item["rule"], *item["proof"]]:
        ref["sha256"] = fingerprint(root, item, ref)
    distinct_receipts(item)
    return MARKER + "\n" + json.dumps(item, indent=2, ensure_ascii=False) + "\n```"


def blocks(raw):
    lines = raw.decode("utf-8-sig").replace("\r\n", "\n").split("\n")
    start = None
    fence = None
    for pos, line in enumerate(lines):
        if line == MARKER:
            require(fence is None, "record inside another fence")
            require(start is None, "nested marker")
            start = pos + 1
        elif start is not None and line == "```":
            yield start, decode("\n".join(lines[start:pos]))
            start = None
        elif re.match(r"(?:\s*>)*\s*(?:`{3,}|~{3,})\s*ymas-record", line, re.IGNORECASE):
            raise ValueError("unsupported marker")
        elif start is None:
            match = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
            if match and fence is None:
                fence = match[1]
            elif match and match[1].startswith(fence) and not match[2].strip():
                fence = None
    require(start is None, "incomplete record")


def index(root, owners):
    require(0 < len(owners) <= 32, "provide 1..32 owners")
    hashes, records, retired = {}, {}, set()
    for path in sorted(owners):
        require(path.endswith(".md") and path not in hashes, "owner must be distinct Markdown")
        raw = load(root, path)
        hashes[path] = digest(raw)
        count = 0
        for line, item in blocks(raw):
            count += 1
            validate(item)
            key = item["id"]
            require(key not in records and len(records) < MAX_ITEMS, "duplicate ID or too many records")
            records[key] = dict(item, origin={"path": path, "line": line})
        require(count, "no records in " + path)
    for item in records.values():
        for key in item["supersedes"]:
            prior = records.get(key)
            require(prior and prior["topic"] == item["topic"] and prior["time"] < item["time"],
                    "missing, cross-topic or non-earlier predecessor " + key)
            retired.add(key)
    validate_transitions(records)
    topics = {}
    for key, item in records.items():
        for ref in [item["rule"], *item["proof"]]:
            if key not in retired or ref.get("kind") in ("operation", "acceptance"):
                require(ref["sha256"] == fingerprint(root, item, ref), "stale " + key + " " + ref["path"])
        if key in retired:
            continue
        topics.setdefault(item["topic"], []).append(key)
    conflicts = sorted(topic for topic, keys in topics.items()
                       if len(keys) > 1 or any(records[key]["status"] == "conflict" for key in keys))
    return hashes, records, retired, conflicts


def stopped(row):
    return (row["status"] in ("blocked", "paused", "conflict")
            or row["blocked"] != "none" or row["acceptance"] == "rejected")


def current_view(row, conflicts):
    if row["topic"] in conflicts:
        return "conflict"
    return "blocked" if stopped(row) else "current"


def snapshot(root, owners, query="", limit=5, history=False):
    require(1 <= limit <= 10 and len(query) <= 128, "invalid result bound or query")
    hashes, records, retired, conflicts = index(root, owners)
    lineage = {key for key in records if key.casefold() == query.casefold()}
    if lineage:
        for row in sorted(records.values(), key=lambda item: item["time"]):
            if lineage.intersection(row["supersedes"]):
                lineage.add(row["id"])
    results = []
    stops = []
    for key, row in records.items():
        if key not in retired and stopped(row):
            stops.append({name: row[name] for name in ("id", "topic", "status", "operation", "blocked",
                                                       "owner", "acceptance", "origin")})
        if key in retired and not history:
            continue
        if lineage:
            if key not in lineage:
                continue
        elif query.casefold() not in json.dumps(row, ensure_ascii=False).casefold():
            continue
        state = "historical-unchecked" if key in retired else current_view(row, conflicts)
        results.append(dict(row, view=state))
    results.sort(key=lambda row: (row["view"] != "historical-unchecked", row["time"], row["id"]), reverse=True)
    return dict(format="ymas-view-v2", owners=hashes, conflicts=conflicts, stops=stops,
                query=query, limit=limit, history=history, matches=len(results), rows=results[:limit])


def read_input(limit):
    raw = sys.stdin.read(limit + 1)
    require(len(raw) <= limit, "oversized input")
    return decode(raw)


def main():
    parser = argparse.ArgumentParser(description="Local handoffs. Read JSON drafts or compare snapshots on stdin.")
    parser.add_argument("mode", choices=["prepare", "read", "check"])
    parser.add_argument("owners", nargs="*")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--query", default="")
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--history", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    if args.mode == "prepare":
        require(not args.owners, "prepare takes a draft on stdin")
        print(prepare(root, read_input(65536)))
        return 0
    view = snapshot(root, args.owners, args.query, args.limit, args.history)
    if args.mode == "check":
        received = json.dumps(read_input(MAX_FILE), sort_keys=True, allow_nan=False)
        require(received == json.dumps(view, sort_keys=True), "stale or mismatched snapshot")
    else:
        print(json.dumps(view, ensure_ascii=False, indent=2))
    return 3 if view["conflicts"] or view["stops"] else 0


if __name__ == "__main__":
    sys.stdin.reconfigure(encoding="utf-8-sig")
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except (ValueError, OSError, RecursionError) as exc:
        print("Unverified:", exc, file=sys.stderr)
        sys.exit(2)
