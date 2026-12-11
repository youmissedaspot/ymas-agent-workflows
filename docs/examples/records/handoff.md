# Synthetic reopen handoff

Version: v1

```ymas-record-v1
{
  "id": "reopen-1",
  "topic": "reopen",
  "time": "2026-01-01T10:00:00Z",
  "scope": "Synthetic build A",
  "authority": "design owner",
  "status": "open",
  "decision": "Repair identity",
  "why": "The original ID changed",
  "owner": "developer",
  "next": "Preserve the ID",
  "blocked": "none",
  "gaps": "Cancel untested",
  "acceptance": "pending",
  "operation": null,
  "supersedes": [],
  "rule": {
    "path": "spec.txt",
    "locator": "REOPEN-7",
    "sha256": "b6451ad70417ecd1a5503713d2b65c53b2b6e566c4a2e93882df6973f98a563e"
  },
  "proof": [
    {
      "path": "proof.txt",
      "locator": "replay-1",
      "kind": "persistence",
      "result": "fail",
      "observed": "Different item",
      "sha256": "28726c86592a88579de6a53014c9777c29eaea729ba57377c6ec09a9ef781432"
    }
  ]
}
```

```ymas-record-v1
{
  "id": "reopen-2",
  "topic": "reopen",
  "time": "2026-01-02T10:00:00Z",
  "scope": "Synthetic build B",
  "authority": "design owner",
  "status": "open",
  "decision": "Retain the identity fix and check cancel separately",
  "why": "The replay now preserves item identity",
  "owner": "client reviewer",
  "next": "Exercise cancel and confirm the item is unchanged",
  "blocked": "none",
  "gaps": "Cancel untested",
  "acceptance": "pending",
  "operation": null,
  "supersedes": [
    "reopen-1"
  ],
  "rule": {
    "path": "spec.txt",
    "locator": "REOPEN-7",
    "sha256": "b6451ad70417ecd1a5503713d2b65c53b2b6e566c4a2e93882df6973f98a563e"
  },
  "proof": [
    {
      "path": "proof.txt",
      "locator": "replay-2",
      "kind": "persistence",
      "result": "pass",
      "observed": "Item 42 reopened twice",
      "sha256": "28726c86592a88579de6a53014c9777c29eaea729ba57377c6ec09a9ef781432"
    }
  ]
}
```
