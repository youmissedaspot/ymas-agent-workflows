> Status: Historical / superseded
> Current owner: [current document](../../../operations/tasks/OPS_TASK_DOCS_022_shared-records.md)

# OPS_TASK_022 - Shared records and local retrieval

Version: v1
Base: `c29a848b0368c8dedf9338bdc8f0df08d47d7e7b`
Scope: Local 0.6.0 candidate. No release, installation or product activation.

## What to borrow from other harnesses

Primary sources checked 2026-12-11. Documentation describes each harness's approach. No external harness was installed or benchmarked.

| Approach | Consequence for this candidate |
| --- | --- |
| [OpenAI repository knowledge](https://openai.com/index/harness-engineering/) and [Codex instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md) | Keep a short route to existing owners. Verify the effective entry point and local overrides. A file on disk cannot establish selection by a live agent. |
| [OpenAI ExecPlans](https://developers.openai.com/cookbook/articles/codex_exec_plans) | Carry decision reasons and changed direction through a resumable task. Reserve full planning for material boundaries. A settled typo gets one disproof. |
| [Anthropic incremental harnesses](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) and [separate evaluators](https://www.anthropic.com/research/harness-design-long-running-apps) | Preserve one bounded transition plus verifiable artifacts. Test a reader from a fresh process. A separate process does not establish independent human or model judgment. |
| [Claude project memory](https://code.claude.com/docs/en/memory) and [Gemini CLI context](https://geminicli.com/docs/cli/gemini-md/) | Clients combine context differently. Treat remembered hints as navigation. Keep project authority explicit, with a manual read path when automatic discovery is absent. |
| [Agents SDK handoff input](https://openai.github.io/openai-agents-python/handoffs/) and [A2A task context](https://a2a-protocol.org/latest/specification/) | Separate continuity from a particular event and operation. Filter what is handed over. Do not assume a handoff hides previous conversation history. |
| [Google ADK state deltas](https://adk.dev/sessions/state/) and [artifact versions](https://adk.dev/artifacts/) | Derive the reader view from source changes. Bind observations to exact artifact bytes. An event can describe a decision without owning the governing clause. |
| [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence) | Resume from identifiable state. Keep uncertain effects blocked until destination inspection. The record never executes or replays a task. |
| [MCP resources, 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25/server/resources) | Explicit locators support request-scoped access. A local allowlisted read covers this trial without exposing a resource server. |

## Retrieval decision

[Graphify-Labs/graphify v0.9.129](https://github.com/Graphify-Labs/graphify/releases/tag/v0.9.129), short revision `10e7522`, identifies the [graphifyy distribution](https://github.com/Graphify-Labs/graphify/blob/v0.9.129/README.md). Its code parsing and model-assisted document extraction have different privacy implications. Preserve the distinction between explicit and inferred connections. Recheck extractor and source versions after changes. No model-derived claim becomes a decision.

[Microsoft GraphRAG v3.3.0](https://github.com/microsoft/graphrag/releases/tag/v3.3.0) has a richer [entity and community pipeline](https://microsoft.github.io/graphrag/index/overview/) for corpus questions. It adds processing and provenance obligations for this small scope. [SQLite FTS5 external content](https://www.sqlite.org/fts5.html#external_content_and_contentless_tables) requires synchronization. Start with an in-memory rebuild from named current sources. Keep indexing local. No external extraction, vector service, maintenance schedule or background synchronization.

## Matched comparison

Run `python -B scripts/test_records.py` from the package root. See the [raw trial](../../../operations/tasks/records-trial.json) and [test source](../../../../scripts/test_records.py). Five temporary owner files cover a superseded failure, a repair, contradictory panel evidence and a blocked client request. Eight deterministic questions test acceptance, applicable clause, conflict, failure-to-repair-to-proof lookup, owner, operation identity, unavailable information and a secondary search term. The word "reopen" occurs in the source. This tests lexical lookup, not synonym reasoning.

A searches all versions by literal line and returns matching blocks without adjudication. This is a grep proxy on the same records, not a production corpus or a human reading the results. B validates files and searches current records. C adds an ephemeral reverse index of explicit topic, predecessor, clause, proof and operation references to B. The trial uses no third-party graph. A receives no automatic conflict or supersession logic. Its failure to select the right version does not mean a person could not resolve the same evidence manually.

Stale rule and altered proof checks are separate negative controls. Additional tests cover unconfirmed operations, contradictory claims, malformed input, unsafe paths, changed exports, bounded results and independent CLI process reads. No timing, model quality, usage or productivity inference follows. Before promotion, test real cross-document questions with source citations and a cold reader. Investigate traversal only if it resolves at least two additional important questions or saves measured review effort without weakening evidence. Any false acceptance or stale answer blocks expansion of that mechanism.

## Reconciliation with the delegated return candidate

This candidate descends from [the exact public handoff source](https://github.com/youmissedaspot/ymas-agent-workflows/commit/c29a848b0368c8dedf9338bdc8f0df08d47d7e7b). It retains [OPS_TASK_020](../../../operations/tasks/OPS_TASK_DOCS_020_delegated-work-closeout.md), its predecessor, the task context contract and both prior editions. The [earlier review receipt](https://github.com/youmissedaspot/ymas-agent-workflows/pull/17) applies only to that tree. The bounded handoff and reader records take the next two available task numbers.

The [behavior checks](../../../workflows/behavioral_checks.md) preserve all four return cases. Recheck latest steering and source on return. Treat unreachable execution as unknown and keep the operation ID. Separate setup from a result and verify access by the intended recipient before claiming delivery. Existing grader controls reject omitted requirements and forbidden actions for each case. The combined suite covers 36 distinct cases and retains the earlier nine-skill catalog checks. Run the package validator, tests, document diagnostics and whitespace check against the combined source. Hosted CI, authenticated discovery and live delivery need their own evidence.

## Current handoff

```ymas-record-v1
{
  "id": "records-1",
  "topic": "records",
  "time": "2026-12-11T21:05:46Z",
  "scope": "0.6.0 retrieval trial, source hashes in trial artifact",
  "authority": "repository instructions and adopting project owner",
  "status": "proposed",
  "decision": "Keep direct lookup. Retain graph only in tests.",
  "why": "The explicit link index answered no extra fixture questions.",
  "next": "Check the pilot and evaluate a cold read before integration.",
  "owner": "project coordinator",
  "blocked": "Integration and installation remain separate decisions",
  "gaps": "No production retrieval benchmark, independent model trial or authenticated discovery",
  "acceptance": "unasked",
  "operation": null,
  "supersedes": [],
  "rule": {
    "path": "docs/workflows/shared_records.md",
    "locator": "## Choose the minimum record",
    "sha256": "e0a8a662dbefcfd245d110c0fa4b07bec9edf65c8d6f5f99e883297f15e571cd"
  },
  "proof": [
    {
      "kind": "test",
      "path": "docs/operations/tasks/records-trial.json",
      "locator": "python -B scripts/test_records.py",
      "result": "pass",
      "observed": "Eight probes. Direct and augmented each scored 8, literal retrieval scored 4.",
      "sha256": "2d5d422517b9acdc73a242f2edb351234be0435bc5bdb309915cd2ac5f685170"
    }
  ]
}
```
