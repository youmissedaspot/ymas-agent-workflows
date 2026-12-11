# OPS_TASK_023 - Public source receipt for YMAS 0.6.0

Version: v1
Status: Integration observed. Tag-event macOS execution unverified.
Observed: 2026-12-11
Scope: Published Git objects and hosted checks through merge #18.

## Integration observed

[Pull request #18](https://github.com/youmissedaspot/ymas-agent-workflows/pull/18) integrated candidate `a182562578c5b46c692472387b725977a0c09922` with base `0b55ccf0fe92bf29ade0e28385ff17afc6307772`. The [merge commit](https://github.com/youmissedaspot/ymas-agent-workflows/commit/f1cacdb195902bba13712e9bdd7ad9048dd476a6) on main is `f1cacdb195902bba13712e9bdd7ad9048dd476a6`. Candidate and merge both have tree `1f17d7a3f4d897b2e943ddd43c38c6601abc18ab`. Compare the parent list and tree with `git show -s --format="%H %P %T" f1cacdb` and `git rev-parse a182562^{tree}`.

The [annotated v0.6.0 tag](https://github.com/youmissedaspot/ymas-agent-workflows/tree/v0.6.0) has object `fa8cc737e9f460e3af66ff91c9500936ad2d8f37`, commit `56332b47ac4d9ba9e99ef5237ac64c09f807b477` and tree `e5adf53c2b59d238df552f4b86f5fd58ad9cbe10`. Only README.md differs from the merge. Verify with `git diff --numstat v0.6.0 f1cacdb`. The shorter README is on main.

## Hosted results

| Source and event | Package | Linux install | Windows install | macOS install |
| --- | --- | --- | --- | --- |
| [56332b4 branch](https://github.com/youmissedaspot/ymas-agent-workflows/actions/runs/48879332984) | Passed | Passed | Passed | Passed |
| [v0.6.0 tag](https://github.com/youmissedaspot/ymas-agent-workflows/actions/runs/48879578261) | Passed | Passed | Passed | [Cancelled before execution](https://github.com/youmissedaspot/ymas-agent-workflows/actions/runs/48879578261/job/150317282634) |
| [Main merge](https://github.com/youmissedaspot/ymas-agent-workflows/actions/runs/48881100768) | Passed | Passed | Passed | Passed |

The [short README candidate run](https://github.com/youmissedaspot/ymas-agent-workflows/actions/runs/48880743299) passed. The tag run failed overall. No macOS runner was available for its job. The same commit passed on macOS in the branch run, which leaves tag-event execution unverified.

This receipt records observed integration. It grants no future permission and makes no claim of a live installation, human acceptance or verified model routing. The [handoff](OPS_TASK_DOCS_022_shared-records.md#post-merge-handoff) names the remaining action. No hosted result here covers a later local change.
