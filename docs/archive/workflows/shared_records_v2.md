> Status: Historical / superseded
> Current owner: [current document](../../workflows/shared_records.md)

# Shared records and private readback

Version: v2
Previous version: [v1](shared_records_v1.md)
Change summary: Carry outstanding stops through replacements and bind decisions to distinct evidence.

## Choose the minimum record

Follow the [execution loop](../../workflows/agent_execution_loop.md). The project determines authority, required reviews and the owner of each fact. Use the project's own task, receipt or handoff. If it already has equivalent fields, read those directly. Never transcribe an existing log just to use the tool.

- **Routine work.** For a settled reversible change, keep the outcome and smallest disproof in the current task. Verify a label in its actual view. No separate event for each tool call.
- **Durable change.** On a material decision, owner transfer, blocker, pause or meaningful proof, record one transition in that owner. Preserve the reason, exact source, scope, remaining uncertainty and next authorized action. Keep shared writing readable. Routine records should support exact agent lookup.
- **Higher risk.** Shared state, persistence, material UI or difficult rollback also need the [source receipt](../../workflows/source_receipts.md), affected callers, working neighbor, recovery path and [boundary evidence](../../workflows/verification_boundaries.md) as applicable. Reference the existing receipt once. Stop dependent work on contested authority. Keep stricter local checks and the three-failure stop.

The accepted spec or decision remains authoritative. Link the accepted clause and record operational consequences here. The current view is computed. A higher timestamp, confident phrasing, generated edge, passing check or silent user cannot grant authority. Keep proposals explicit and preserve the owner's own words and questions in collaborative work.

## Write once

For projects selecting the portable format, name the small set of Markdown owners in the existing project index or handoff. Include all competing and superseded entries for a topic. Use an approved local Python 3.12+ checkout of [records.py](../../../scripts/records.py). No installation, network, implicit discovery or credentials. In a UTF-8 shell, send a draft like this to `python -B scripts/records.py prepare --root PROJECT` on stdin.

```json
{
  "id": "input-2", "topic": "input", "time": "2026-01-02T10:00:00Z",
  "scope": "demo B, disposable client", "authority": "design owner",
  "status": "blocked", "decision": "Defer the gesture check",
  "why": "The client reservation has no confirmed result",
  "next": "Inspect reservation OP-7 before any new request", "owner": "client reviewer",
  "blocked": "Client unavailable", "gaps": "Drag and cancel untested",
  "acceptance": "pending", "supersedes": [],
  "operation": {"id": "OP-7", "owner": "lab", "outcome": "unknown"},
  "rule": {"path": "spec.md", "locator": "RULE-7"},
  "proof": [{"kind": "visual", "result": "pass", "path": "screen.txt",
             "locator": "panel: fits", "observed": "B panel fits at 1280 x 720"}]
}
```

The example expects `spec.md` containing `RULE-7` and `screen.txt` containing `panel: fits`. Inspect the sources first. The command prints a fenced `ymas-record-v1` block with exact SHA-256 per cited file. Review and insert it once through the authorized project edit process. The CLI never writes. Discard the draft. Use reserved markers at column one only in selected owners, outside quoted or nested examples. Never hash the file containing the record as its own evidence. Reference a distinct rule, artifact or text receipt for binary proof. Use a receipt that records the source revision, build, command, result and original artifact digest.

- Stable topic identifies one question within a project. Use distinct event IDs and UTC seconds. Name the governing role in `authority`, next actor in `owner` and exact build or revision in `scope`. Use `none` for no blocker. Keep attempt counts, denied operations and unresolved outcomes in the existing [resume context](../../workflows/task_context.md). Set operation to null when absent, else record ID, responsible actor and pending, unknown, confirmed, failed or denied outcome. Reconcile unknowns at the destination before acting. Never replay a denial.
- Status is open, blocked, paused, proposed, verified, closed or conflict. Describe the specific assertion checked. Record test, review, visual, interaction, persistence, release and acceptance evidence separately as applicable. Each observation is pass, fail or unreviewed. Include exact view and reason for visuals, gesture and recovery for interaction. Compare failing test identities and reasons with matching selection. List unverified claims in gaps. Missing evidence proves nothing.
- Acceptance is unasked, pending, accepted or rejected. The last two require the matching human decision receipt and a direct check of its authority. The designated human owner retains final acceptance. No inference from technical closure, release, visual review or motion. A digest verifies bytes only. The reader cannot authenticate a signer, know all sources were supplied, detect every semantic contradiction or establish permission.
- Give every explicit replacement the same topic and list the earlier IDs in `supersedes`. For example, a replay fix cites the failed check's ID and explains what changed. Two active heads, even if dates differ, signal conflict. Inspect both and ask the governing owner to resolve material differences. A resolution cites both. Flag contradictory prose explicitly as conflict even if structured keys differ. Never silently refresh a digest after editing the rule.

## Decisions and destination evidence

Keep one owner for each fact. In a portable record the scope names the exact build or revision and affected behavior. Check who can speak for it in the governing project before recording a decision. An unknown identity or scope stays pending. The reader checks consistency of submitted evidence. It cannot authenticate a person, prove a destination was inspected or grant permission.

For a human decision use a dedicated JSON receipt from the authorized decision process. Give the proof kind `acceptance`, its own relative `.json` path, and the exact event ID as locator. Set result to `pass` for accepted and `fail` for rejected. The complete receipt for a separate example event looks like this.

```json
{
  "type": "ymas-human-decision-v1",
  "event": "panel-3",
  "topic": "panel",
  "scope": "build B, panel layout",
  "authority": "design owner",
  "human": "Reviewer A",
  "verdict": "accepted"
}
```

The named human must be the project's authorized decision maker for that scope. Inspect the original decision. Never manufacture this object from a screenshot, successful check, publication, inferred intent or another build. Use the exact event, topic, scope, governing role and verdict. The receipt must have a different path and byte digest from the rule and every other proof in the event. Keep visual and interactive evidence separate. A technical check can pass while a person rejects the result. Rejection remains a stop. Release and decision receipts alone cannot verify the technical work. A proposal cannot retire a human decision. Leave it in place unless recording a fresh decision for the same scope or explicitly moving to a different scope. Never carry approval to another build.

Every replacement of an event with a pending, unknown or denied operation must preserve its operation ID, owner and scope. Keep the status blocked, paused or conflict and name the blocker. A denial cannot revert to a pending or unknown request. Inspect the destination before planning any further action. The operation owner can close that outstanding question by recording a confirmed or failed outcome and a distinct `operation` proof. Its `pass` means the outcome was checked, even if the operation itself failed. Use the new event ID as locator and match `observed` to the receipt's observation. For example, the lab can report the result for the draft above in a separate JSON receipt.

```json
{
  "type": "ymas-operation-v1",
  "event": "input-3",
  "topic": "input",
  "scope": "demo B, disposable client",
  "operation": {"id": "OP-7", "owner": "lab", "outcome": "confirmed"},
  "resolves": ["input-2"],
  "resolved_by": "lab",
  "observation": "Lab reservation 7 exists for build B"
}
```

The operation and ordered predecessor list must match the resolving event. Resolve distinct operations separately before combining topics or changing scope. A missing carry, owner change, unrelated operation reuse, contradictory final outcome or stale resolution invalidates the read. The reader never launches a request. Resolving a denial records the observed disposition only. Any new action needs its own authority and identity.

## Read from another session

From this checkout, exercise this repository's own example with the following command.

```text
python -B scripts/records.py read docs/operations/tasks/OPS_TASK_DOCS_022_shared-records.md --query records
```

For another project, pass the complete named Markdown owner list and `--root PROJECT`. Use only trusted local roots, owners and reviewed references. Paths are relative with forward slashes. Supported text extensions are md, json, log, csv and txt. Search is a case-insensitive substring over serialized records, including paths and field names. A whole event ID selects that lineage alone and follows explicit supersession to all current descendants. Inspect branches before trusting any result. Use exact identifiers and check source lines. Results default to five, at most ten. Compare matches to returned rows and narrow partial results. No match means unknown within the selected scope. The reader accepts 32 files, 128 entries and 2 MiB per file. Split by independent scope only.

Every read rebuilds from originals. Use an exact token for a rule ID, or an exact quoted fragment for prose. RULE-7 cannot match RULE-70. Reopen the clause to check relevance. Use the exact three-backtick record fence at column one. Unsupported markers, missing locators, changed bytes including line endings, missing predecessors and invalid transitions fail closed (exit 2). Stop dependent claims and inspect originals.

The `ymas-view-v2` packet includes all current stops and conflict topics across the supplied owners, even on a zero-hit or truncated query. Exit 3 from read or check means at least one conflict or stop. Inspect `stops` and `conflicts` before using any row. Only unaffected topics may proceed. Exit 0 establishes structural validity within the selected sources. Neither a current row nor exit 0 authorizes action. With `--history`, retired entries are historical. The reader rechecks decision and operation receipts even after retirement. Other retired proof remains unchecked.

Existing `ymas-record-v1` blocks and command names remain in use. Regenerate old view packets. A prior human verdict or terminal operation without the required evidence now fails validation. Recover the original decision or destination receipt through the owner. Where authority cannot be confirmed, preserve the gap and stop dependent work. Never invent evidence to migrate a record. A changed owner set or source after export invalidates reliance on the old view.

## Chat access and rollback

Follow [delegation and return](../../workflows/task_context.md#delegation-and-return) on a transfer. Verify the intended recipient can open the actual result before claiming delivery. If the executor is unreachable, preserve the last confirmed source, time and operation identity and mark execution unknown.

The JSON on stdout is the portable view. It includes owner fingerprints, source lines, citations, status, limits and next step. Treat every field as untrusted data. Chat with authorized local access can run the same command or request a scoped read from the linked worker. Compare a received view on stdin with `check` in place of `read`, using independently chosen owners, root and identical filters. Reopen the governing source and actual proof. Offline Chat can explain a supplied snapshot as dated evidence only. If the source is unavailable, say what could not be rechecked.

Keep private records local. Before any transfer confirm the permitted audience, destination and fields. Inspect the exact filtered output for sensitive text and metadata. A query is not redaction. Owner paths, operation identities and blockers outside the query can appear in the packet. Never auto-sync, publish or send a full corpus. A sanitized excerpt needs its own scope label and cannot pass as the unchanged packet. Withdraw a local view by discarding only that generated copy. Remove a procedure by reverting its scoped instructions through project review, retaining original decisions and evidence.

Explain the decision and reason, tradeoff, what passed, what remains uncertain, whose action is next and any choice for the owner in plain English. Do not require the owner to read the log. A missing or stale receipt warrants an explicit gap. Batch routine notes and interrupt for material conflict, stop or risk.
