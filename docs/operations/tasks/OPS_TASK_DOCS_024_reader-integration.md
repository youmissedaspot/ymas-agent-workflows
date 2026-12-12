# OPS_TASK_024 - Public reader integration

Version: v1
Status: Integration observed for PR #19
Scope: Public source and hosted results for the 0.6.0 reader on main

## Integration observed

[PR #19](https://github.com/youmissedaspot/ymas-agent-workflows/pull/19) merged `63d932ce6e2b43f09be4687d0624ebf605d5dbfe` into `f1cacdb195902bba13712e9bdd7ad9048dd476a6` as [5a88ea47c992889e5edda936e0ef75d0798e7b28](https://github.com/youmissedaspot/ymas-agent-workflows/commit/5a88ea47c992889e5edda936e0ef75d0798e7b28). Check both trees with `git show -s --format="%H %T %P" 5a88ea4 63d932c`. Both are `44674448a4ba9feb98b7dcd5cbd806b7a7c9a13e`.

## Hosted results

The [main run](https://github.com/youmissedaspot/ymas-agent-workflows/actions/runs/48887102925) passed package validation and the Linux, Windows and macOS installation jobs. This commit's reader exports v2. The [earlier tag](OPS_TASK_DOCS_023_public-source-receipt.md#hosted-results) has a different reader with the same version label. Its macOS job never ran.

These results cover only that merge. See the [current handoff](OPS_TASK_DOCS_022_shared-records.md#reader-revision) for the next comparison. This receipt does not establish approval, installation in a user environment or model selection.
