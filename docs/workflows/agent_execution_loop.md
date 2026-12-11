# Agent execution loop

Version: v2.5
Previous version: [v2.4](../archive/workflows/agent_execution_loop_v2dot4.md)
Change summary: Route material transitions through one shared record.

For substantive work, plan, implement, then test each bounded change before moving on. The adopting project's authority and required checks take precedence. A requested review is not permission to repair, integrate or publish.

## Choose the smallest sufficient plan

Read the repository instructions and local and package indexes. Load only applicable contracts. Resolve [same-name ambiguity](task_context.md#roles-and-selected-contracts). Inspect governing clauses, current state, affected callers, implementation and tests. Use a fresh [Feature Map](feature_maps.md) for discovery, never instead of original sources. Consult history when intent is unclear.

- **Settled, isolated change:** name the outcome and the smallest check that could disprove it. Use the existing task. A corrected label needs the correct text in its actual view, not a new specification or another reviewer unless required.
- **Shared behavior, persistence or material UI work:** identify the affected boundary and one working neighbor to preserve. Plan the original reproduction, its negative or recovery case and the actual entrypoint. Expand verification with the risk.
- **Unresolved consequential choice:** identify who owns the conflicting rule or materially different behavior or architecture. Stop dependent work, route to the [specification workflow](specification_driven_development.md) and continue only independent authorized work. Preserve required full-set reviews.

After inspection and before proposing substantial work, give one plain [Understanding Check](human_understanding.md#understanding-check) covering the problem, affected behavior, authority, constraints and genuine unknowns. Do not turn it into another approval gate. Resolve integration boundaries before writes.

## One brief when needed

When a decision, owner, blocker or material result changes, use the [shared record](shared_records.md) in the existing owner. Read current sources before resuming. A routine step needs no separate log.

Reuse the current task or [resume context](task_context.md). Link the owning rule and evidence once. No new file or fixed format is required. For example:

> Fix [observed failure] so [outcome]. Preserve [neighbor or exclusion]. Verify via [entrypoint, expected observation and recovery]. [Decision owner or stop condition if needed.]

Batch unrelated notes for the next pass. Honor a stop immediately; reassess material steering, conflict or risk before continuing. At interruption retain the source, partial work, pending operations, failed unit and count, known stops, acceptance owner and next authorized action. On resume check live state and operation identity before retrying anything.

## Implement within bounds

Make the smallest valid change. Apply the [no-code-comments rule](../rules/code_comments.md) and its verification check. Keep reasoning in specification owners and surface unresolved notices or directives. A material [architecture discrepancy](specification_driven_development.md#architecture-discrepancy) goes back to its owner immediately, even with passing tests.

## Verify the claim

Run required checks and record observations against the exact source. Use [boundary verification](verification_boundaries.md) for actual callers, lifecycle, fixtures and maintained tools.

- For a visual change, record build, view, verdict (pass, fail or not reviewed) and one observable reason. Missing or stale evidence is not a pass. For motion or interaction, exercise the gesture and its recovery in the actual client. A still cannot prove responsiveness. Verify saved state and downstream effects separately when relevant.
- When comparing failures, align the target, environment and selection; compare test identities and failure reasons, including skipped or unrun coverage. Report new, changed, resolved and persisting failures. Matching counts alone cannot establish inheritance. If evidence is missing, report unknown.
- On failure, retain expected versus observed, cause class, evidence, scope and attempt count. Repair only the failed unit if authorized, then rerun the original check and protect working neighbors. Never retry or reroute a known blocker or denial. After three failed repairs of the same unit, stop patching. Seek a fresh review of evidence, authority, decomposition, ownership and architecture; require a materially different plan before another attempt.

## Close once

Use [agent-facing contracts and owner summaries](human_understanding.md#choose-the-reader). Update affected durable owners, maps and tools; check freshness and remaining obligations. Bind consequential review and integration to one [source receipt](source_receipts.md); reconcile current state and next deltas after integration. Repeat with fresh state until required work is complete or blocked. Report the change and consequence, what was actually observed, any limit or decision and who acts next. Separate technical verification, visual review, release and human acceptance.
