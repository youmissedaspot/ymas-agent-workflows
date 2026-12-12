# Lightweight adoption in existing repositories

Version: v1.2
Previous version: [v1.1](../archive/workflows/repository_adoption_v1dot1.md)
Change summary: Verify the reader independently of a package label before relying on checked views.

## Select the right owner

Use the user's authorized project list and each project's current index, source
root, remote, and selected instructions. Group equivalent remotes and worktrees;
identify the actual active source, including a separate spec owner if applicable.
Exclude archives, vendor dependencies, caches, quarantines, generated builds and
unrelated copies. If ownership, existing changes or policy conflicts
are unresolved, leave that target pending and continue with independent targets.
A workflow rollout does not restart a paused project, replace its scope, authorize
a release, or permit changes to global settings or installations.

## Apply once

Check the approved, readable source against its [receipt](source_receipts.md).
Verify any installation before calling it active. For checked records, pin the
approved commit, [reader SHA-256 and view format](shared_records.md#verify-the-reader).
Check the actual selected package before use. Standalone guidance below carries
no reader or automatic validation. Do not substitute same-named
standalone skills. For authorized adoption use an isolated [workbranch](../rules/multi_agent_workbranches.md).
Update the existing project workflow owner in place. Replace placeholders; keep
the pointer portable across authorized environments. Where no install is selected,
pin a reachable approved revision and relative path, not an unavailable cache.
If the source cannot be reached, omit that dependency. A local procedure can be
adopted independently; never call it an installed package.

> Use the verified ymas-agent-workflows [version, revision and location] starting
> at INDEX.md. This project's authority and acceptance rules govern. Plan one bounded
> change, implement and test the original case plus a working neighbor. Optimize routine
> specs for agent lookup and verification; keep coauthored specs readable. Explain
> decisions, tradeoffs, evidence and limits in plain language. [Owner] retains final
> acceptance.

If no portable package is approved or available, add only the missing parts of
this standalone procedure to the existing project instructions. The source
revision is provenance, not a runtime dependency. Never replace local authority.

> Local procedure adapted from YMAS [tested version and revision]. Project rules
> govern. Plan one bounded change, implement, then test the actual entrypoint and
> recovery before moving on. Batch notes unless a stop, conflict or risk intervenes.
> Preserve working neighbors. After three failed repairs of one unit, stop for
> fresh review and a different plan. Keep routine Markdown precise for agents:
> stable rule IDs, status, source precedence, invariants and linked examples or proof.
> Preserve coauthored readability. Report consequences, tradeoffs, tests and limits
> in plain language. Visual review, behavior and release are separate from final
> acceptance by [owner]. For material visuals, record the exact build, view,
> pass/fail/not reviewed and reason; test motion in the client. Compare test
> failures by identity and reason, not totals. No comments in code; keep
> rationale in the owning spec. Stop on conflicts or denied actions.

Keep existing checks and more specific policies, including the governing
[code rule](../rules/code_comments.md) and any required specialist review. Do
not copy the package, rewrite specs to fit a template, or add a second status log.
If equivalent guidance already exists, report a no-op. Review each touched file
and confirm another application would add nothing.

## Verify before widening

Keep a single [shared record](shared_records.md) in the existing handoff or task when its triggers apply. Where the CLI is unavailable, use the local equivalent fields and inspect original sources directly. Exercise a stale proof and a change of owner before widening. No new service or export follows from adoption.

Pilot one repository first. From its actual entrypoint resolve the governing
project clause and, for a package-backed rollout, the selected package, INDEX
and relevant skill. For a standalone overlay, verify the complete procedure
is available locally without external files. Check links, targeted
diff, local documentation rules and a representative routing example: a settled
label correction should not reopen product decisions, while disputed ownership
must stop dependent work. Preserve acceptance and existing code/test requirements.
Record the repo and revision, changed pointer, verification result or blocker,
and reversibility once. Distinguish staged source, integrated policy, installed
bytes, authenticated skill selection and tested behavior. A pointer is not proof
of any later stage. Stop rollout on wrong routing, scope drift or lost safeguards;
restore only this change through the authorized repository review process.
