# Workflow index

Start with the request, not the backlog. For an authorized, settled change, use the [execution loop](docs/workflows/agent_execution_loop.md) and its affected owner. Open only relevant routes below. For a handoff or pause, [pass the delta](docs/workflows/agent_execution_loop.md#one-brief-when-needed).

`INDEX.md` routes the task; each `SKILL.md` defines when and how to run its workflow; follow the selected skill for its templates, examples and checklists. An adopting repository's own authority and specifications control its product truth.

## Run and govern development work

- Follow this package's agent instructions → `AGENTS.md`
- Run substantive work to completion → `docs/workflows/agent_execution_loop.md`
- Isolate repository writes by task → `docs/rules/multi_agent_workbranches.md`
- Keep code free of comments and preserve reasoning in specifications → `docs/rules/code_comments.md`
- Maintain this package's documentation → `docs/OPS_WORKFLOW_001_documentation_standard.md`
- Version documents while keeping current owners in place → `docs/workflows/document_versioning.md`

- Write once and query a decision, blocker, proof or handoff via [shared records](docs/workflows/shared_records.md) and the [read-only CLI](scripts/records.py).

## Human understanding

- Check understanding before substantial work; explain and write clearly → `docs/workflows/human_understanding.md`
- Explain an unfamiliar technical, domain or project concept in adult language → `skills/like-im-5/SKILL.md`

## Evidence and bounded verification

- Offer relevant candidate paths with scoped identities and aliases → `docs/workflows/source_navigation.md`
- Bind review/test/integration to source → `docs/workflows/source_receipts.md`
- Preserve task context, delegated returns, selected contracts and resume invariants → `docs/workflows/task_context.md`
- Verify affected caller lifecycles and classify failures → `docs/workflows/verification_boundaries.md`
- Map capabilities to authority, implementation and verification → `docs/workflows/feature_maps.md`
- Check map structure/raw freshness and export typed graphs → `scripts/check_feature_map.py`
- Diagnose adopted document IDs and edition metadata without writes → `scripts/diagnose_documents.py`
- Inspect routing/scope/resume replay cases and evidence limits → `docs/workflows/behavioral_checks.md`

## Orient or bootstrap a repository

- Explain how to begin or resume YMAS; orientation only → `skills/workflow-orientation/SKILL.md`
- Repository orientation and documentation adoption → `skills/project-bootstrap/SKILL.md`
- Apply and verify an authorized repository overlay → `docs/workflows/repository_adoption.md`

## Evaluate or consolidate existing documentation

- Read-only assessment of the current repository and YMAS fit → `skills/evaluate-repository/SKILL.md`
- Explicit documentation migration; preserve by default, cleanup only when requested → `skills/documentation-consolidation/SKILL.md`

## Specify product and system development

- Prepare consequential product/architecture decisions → `skills/true-spec-worksheet/SKILL.md`
- Route unresolved product or system work → `skills/spec-driven-development/SKILL.md`
- Follow the specification-to-acceptance workflow → `docs/workflows/specification_driven_development.md`

## Audit, investigate, or repair

- Audit behavior and repair verified defects → `skills/audit-repair/SKILL.md`
- Record and investigate bugs; distill lessons → `skills/bug-knowledge/SKILL.md`

## Maintain or install the package

- Understand installation and adoption → `README.md`
- Check plugin identity and components → `plugin.json`
- Check marketplace registration → `.agents/plugins/marketplace.json`
- Inspect past changes only when needed → `docs/operations/tasks/`
