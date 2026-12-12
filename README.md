# YouMissedASpot (YMAS)

YMAS gives Codex a way to pick up an engineering task, check the work, and leave a record the next person or agent can follow.

## Install in Codex

With Git and a Codex CLI that supports plugins, run these commands.

```sh
codex plugin marketplace add YouMissedASpot/ymas-agent-workflows
codex plugin add ymas-agent-workflows@ymas-workflows
codex plugin list --marketplace ymas-workflows
```

Check that the plugin is enabled. For checked handoffs, [verify the reader](docs/workflows/shared_records.md#verify-the-reader) first. Then start a new chat in your project and try this question.

> Where did we leave off? Show me the decision, what passed, and who owns the next step.

Installing the plugin leaves your repository unchanged. To adopt a workflow, choose one from the [index](INDEX.md) and add it to your project instructions.

## Try a handoff

From the root of this checkout, run the sample with Python 3.12 or newer. The 0.7.0 reader needs [fresh exports and updated human receipts](docs/workflows/shared_records.md#migration).

```sh
python -B scripts/records.py read handoff.md --root docs/examples/records --query reopen
```

The first build reopened the wrong item. After the fix, the same item opened twice, but nobody checked what happens on cancel. The client reviewer owns that check. Add `--history` to see the earlier result.

A label fix may need only a quick check in the app. When a decision changes or work passes to someone else, [record the handoff](docs/workflows/shared_records.md) once in the existing task. Include the reason, the evidence, and what’s still open.

Your project’s rules take precedence. The person responsible for acceptance makes the final call.

[Installation details and history at v0.6.0](https://github.com/youmissedaspot/ymas-agent-workflows/blob/v0.6.0/README.md) · [MIT license](LICENSE)
