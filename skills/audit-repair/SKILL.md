---
name: audit-repair
description: Audit a user-scoped target, investigate a failed check, or repair a verified defect when authorized. Ask if no target is established.
---

# Audit and repair

Use when asked to audit, investigate a failed verification, or repair a demonstrated defect. For initial bug intake and durable bug records, use `bug-knowledge`.

## Target Selection Rule

Use the target named in the request or clearly established in the conversation, including a requested whole project. An audit of a named subsystem followed by `$audit-repair` keeps that scope. If the target is missing, ask before auditing. Never select a target from repository state alone, including an open defect, failing test, recent change, roadmap, or next-action record. These sources inform scope; they do not grant authority to act.

Before substantial specification, architecture or implementation, demonstrate a concise [Understanding Check](../../docs/workflows/human_understanding.md#understanding-check) after relevant inspection and before proposing implementation. Keep trivial explicitly authorized work proportional; this is not a new approval gate.

For a requested whole-project audit or comparison of audit reports, use [audit coverage and reconciliation](references/audit_assessment.md). A whole-project request supplies a valid target; choose applicable risks and disclose coverage without imposing every domain checklist. Audit-only scope does not authorize repairs.

## Workflow

1. Bootstrap into the repository: read applicable instructions, governing authority, current context, affected implementation and tests. Treat documented requirements and inferred expectations separately. An adopted [Feature Map](../../docs/workflows/feature_maps.md) can locate governing clauses, actual entrypoints and maintained scenarios; inspect originals and freshness. It does not create an audit target or acceptance authority. Inspect relevant Git history when a behavior's purpose is non-obvious.
2. Report findings with precise evidence and affected boundary. Separate consequence/severity from evidence confidence: reproduced behavior, static evidence, hypothesis or unverified claim. Distinguish implementation defects, fixture/environment failures and specification/authority gaps; use the [finding guidance](references/audit_assessment.md#findings-and-evidence). Do not create a requirement from a surprising observation alone.
3. Before editing after a verified failure, state the failed unit, expected behavior, observed behavior, evidence, allowed repair scope, and boundaries to preserve.
4. Repair the smallest unit that explains the failure. Keep neighboring correct behavior intact; avoid unrelated cleanup. A meaningful [architecture discrepancy](../../docs/workflows/specification_driven_development.md#architecture-discrepancy) stops expansion and returns to the smallest planning/specification owner immediately, even before three failed repairs; do not quietly change architecture to make the repair work.
5. For an authorized confirmed repair, retain the original failure and use or add its smallest meaningful [regression scenario](references/audit_assessment.md#reproduction-regression-and-closure). Rerun that reproduction and relevant verification using maintained tools/scenarios where available; report actual results and unresolved limits. Promote repeated nontrivial verification where warranted. Update only affected map/tool entries after relevant changes, preserving correct neighbors. For changed shared contracts, verify [affected caller lifecycles](../../docs/workflows/verification_boundaries.md). Stop a known blocker or denied action immediately; do not retry or route it through another tool or worker. Retain the failed unit, valid reproduction, cause class, source change and attempt count. If the same narrowly scoped unit fails three repair attempts, stop patching and reconsider specification interpretation, task decomposition, authority, architecture, and implementation strategy before a fourth attempt.

Apply the [evidence checks](../../docs/workflows/agent_execution_loop.md#verify-the-claim) for visual, interactive and inherited-failure claims. In the completion report, distinguish what was implemented, what was verified, tests run, observed results, and any remaining manual acceptance. Compilation or green unit tests establish only what they actually cover.

For authorized code repairs, apply the [no-code-comments rule](../../docs/rules/code_comments.md) and its verification check. Preserve useful reasoning in the owning specification; do not expand a repair into unrelated comment cleanup.

Use the existing [execution loop](../../docs/workflows/agent_execution_loop.md) for applicable durable updates and [source receipts](../../docs/workflows/source_receipts.md) for consequential review/integration evidence. These links add no publication authority or mandatory record triad.
