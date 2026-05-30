# Quantum Network Phase 1 Internal Evidence Run

Run ID: `quantum-network-phase1-20260517T212411Z`
Status: **PASSED**
Collected at: `2026-05-17T21:24:11.463037+00:00`
Host: `Ubuntu-2204-jammy-amd64-base`
Git commit: `27c4d4b741fb17c3f04914e1103eae062e2b8dca`

## Tests

| Test | Status | Duration | Evidence |
|---|---:|---:|---|
| Fragment split + recombine roundtrip | passed | 0.78 ms | `fragment-roundtrip/result.json` |
| 3-node mesh end-to-end smoke | passed | 137.413 ms | `3node-smoke/result.json` |

## Nodes

| Node | Endpoint | Role |
|---|---|---|
| fsn | `http://10.100.0.1:8000` | local fragnode on main server |
| nbg | `http://10.100.0.2:8000` | pharmacy fragnode |
| hel | `http://10.100.0.3:8000` | pharmacy fragnode |

## Evidence Hygiene

- Raw prescription payload logged: `false`
- Bearer tokens logged: `false`
- Payload evidence is represented by SHA-256 hashes only.

## Observation

The live fragnode API currently requires an `actor` query parameter on authenticated endpoints. The smoke test used `actor=quantum-network-phase1-test`. This should be reviewed separately, but it did not block the mesh validation.
