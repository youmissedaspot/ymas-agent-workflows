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
    require(isinstance(item, dict), "expected record object")
    shape(item, FIELDS + [k for k in ("build", "reaccepts") if k in item])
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
    require(item["scope"] == item["scope"].strip(), "trim scope")
    if "build" in item:
        identified(item["build"])
        require(KEY.fullmatch(item["build"]), "invalid build")
    if item["acceptance"] in ("accepted", "rejected"):
        require("build" in item and item["status"] != "proposed", "decision requires a build and a settled event")
    if "reaccepts" in item:
        ids = item["reaccepts"]
        require(item["acceptance"] == "accepted" and type(ids) is list and 0 < len(ids) <= MAX_ITEMS
                and all(isinstance(s, str) and KEY.fullmatch(s) for s in ids)
                and ids == sorted(set(ids)), "invalid rejection IDs")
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
    if re.match(r"^#{1,6}\s", locator):
        require(sum(visible and line == locator for _, line, visible in markdown_lines(raw)) == 1,
                "need one exact visible heading in " + ref["path"])
        return digest(raw)
    before = r"(?<![\w.-])" if locator[0].isalnum() else ""
    after = r"(?![\w-]|\.\w)" if locator[-1].isalnum() else ""
    require(re.search(before + re.escape(locator) + after, raw.decode("utf-8-sig")),
            "missing locator in " + ref["path"])
    return digest(raw)


def identified(value):
    words(value)
    require(value == value.strip() and not re.fullmatch(r"<.*>", value)
            and value.casefold() not in {"unknown", "pending", "none", "unasked", "n/a", "?", "unverified",
                                         "unassigned", "tbd", "todo", "unspecified", "tba", "null"},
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
        expected = dict(common, type="ymas-human-decision-v2", human=value["human"],
                        authority=item["authority"], verdict=item["acceptance"], build=item["build"],
                        decision=item["decision"], why=item["why"], rule=item["rule"],
                        time=item["time"], supersedes=item["supersedes"],
                        reaccepts=item.get("reaccepts", []))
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
    ancestors, operations, outcomes, builds, authorities = {}, set(), {}, {}, {}
    for key, row in sorted(records.items(), key=lambda pair: pair[1]["time"]):
        parents = set(row["supersedes"])
        require(row["status"] != "proposed" or len(parents) < 2, "proposal cannot reconcile competing heads")
        past = set().union(*(ancestors[parent] for parent in parents))
        require(parents.isdisjoint(past), "cite only the latest parents of " + key)
        past.update(parents)
        ancestors[key] = past
        validate_decisions(row, [records[p] for p in past], builds, authorities)
        op = row["operation"]
        inherits = False
        for parent in parents:
            prior = records[parent]
            previous = prior["operation"]
            if row["status"] == "proposed":
                reason = previous["id"] if previous else parent
                require(not stopped(prior) and prior["acceptance"] != "accepted",
                        "proposal cannot retire a stop or decision " + reason)
            if not previous or previous["outcome"] not in UNRESOLVED:
                continue
            name = previous["id"]
            if outcomes.get(name) in past:
                require(previous["outcome"] != "denied", "conflicting denial needs owner review " + name)
                continue
            require(op and op["id"] == name and op["owner"] == previous["owner"]
                    and row["scope"] == prior["scope"] and row.get("build") == prior.get("build"),
                    "carry or resolve operation " + name)
            if previous["outcome"] == "denied":
                require(op["outcome"] not in ("pending", "unknown"), "denial lost " + name)
            inherits = True
        if op:
            name = op["id"]
            require(outcomes.get(name) not in past, "operation already resolved " + name)
            require(name.casefold() not in operations or inherits, "operation reused " + name)
            if op["outcome"] not in UNRESOLVED:
                require(inherits and name not in outcomes, "need one resolution for outstanding operation " + name)
                outcomes[name] = key
            operations.add(name.casefold())


def validate_decisions(row, past, builds, authorities):
    decisions = [prior for prior in past if prior["acceptance"] in ("accepted", "rejected")]
    verdict = row["acceptance"]
    if not decisions and verdict not in ("accepted", "rejected") and "build" not in row:
        return
    require("build" in row, "decision history needs a build ID")
    topic = row["topic"]
    build = row["build"].casefold()
    scope = (topic, " ".join(row["scope"].casefold().split()))
    require(builds.setdefault(scope, build) == build, "scope already names a different build")
    if decisions or verdict in ("accepted", "rejected"):
        require(authorities.setdefault(topic, row["authority"]) == row["authority"], "decision authority changed")
    same = [prior for prior in decisions if prior["build"].casefold() == build]
    rejected = {prior["id"] for prior in same if prior["acceptance"] == "rejected"}
    for prior in same:
        rejected.difference_update(prior.get("reaccepts", []))
    if verdict == "accepted":
        require(row.get("reaccepts", []) == sorted(rejected), "explicitly address every outstanding rejection")
        rejected.clear()
    elif verdict == "rejected":
        rejected.add(row["id"])
    if not rejected and verdict in ("pending", "unasked"):
        require(not any(p["id"] in row["supersedes"] and p["acceptance"] == "accepted"
                        and p["scope"] == row["scope"] for p in same), "missing updated decision for same scope")
    if rejected:
        row["rejections"] = sorted(rejected)


def prepare(root, item):
    validate(item, draft=True)
    for ref in [item["rule"], *item["proof"]]:
        ref["sha256"] = fingerprint(root, item, ref)
    distinct_receipts(item)
    return MARKER + "\n" + json.dumps(item, indent=2, ensure_ascii=False) + "\n```"


def markdown_lines(raw):
    fence = None
    comment = False
    for pos, line in enumerate(raw.decode("utf-8-sig").replace("\r\n", "\n").split("\n"), 1):
        visible = not comment and not fence
        match = re.match(r"^\s*(?:(?:>|[-*+](?=\s)|\d+[.)](?=\s))\s*)*(`{3,}|~{3,})(.*)$", line)
        if fence:
            if match and match[1].startswith(fence) and not match[2].strip():
                fence = None
        elif match and not comment:
            fence = match[1]
        else:
            for token in re.findall(r"<!--|-->", line):
                comment = token == "<!--"
        yield pos, line, visible


def blocks(raw):
    start = None
    for pos, line, visible in markdown_lines(raw):
        if start is not None:
            if line == "```":
                yield start, decode("\n".join(body))
                start = None
            else:
                body.append(line)
        elif line == MARKER and visible:
            start = pos
            body = []
        elif re.search(r"(?:`{3,}|~{3,})\s*ymas-record", line, re.IGNORECASE):
            raise ValueError("unsupported or nested record marker")
    require(start is None, "incomplete record")


def index(root, owners):
    require(0 < len(owners) <= 32, "provide 1..32 owners")
    hashes, records, retired = {}, {}, set()
    ids, spellings = set(), {}
    for path in sorted(owners):
        require(path.endswith(".md") and path not in hashes, "owner must be distinct Markdown")
        raw = load(root, path)
        hashes[path] = digest(raw)
        count = 0
        for line, item in blocks(raw):
            count += 1
            validate(item)
            key = item["id"]
            require(key.casefold() not in ids and len(records) < MAX_ITEMS, "duplicate ID or too many records")
            ids.add(key.casefold())
            topic = item["topic"]
            require(spellings.setdefault(topic.casefold(), topic) == topic, "inconsistent topic spelling")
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
            or row["blocked"] != "none" or row["acceptance"] == "rejected" or bool(row.get("rejections")))


def current_view(row, conflicts):
    if row["topic"] in conflicts:
        return "conflict"
    return "blocked" if stopped(row) else "current"


def reader_digest():
    return digest(Path(__file__).read_bytes())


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
                                                       "owner", "acceptance", "origin", "build", "rejections") if name in row})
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
    return dict(format="ymas-view-v3", reader_sha256=reader_digest(), owners=hashes, conflicts=conflicts, stops=stops,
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
    parser.add_argument("--expect-reader-sha256")
    args = parser.parse_args()
    if args.expect_reader_sha256 is not None:
        require(reader_digest() == args.expect_reader_sha256, "reader revision mismatch")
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
