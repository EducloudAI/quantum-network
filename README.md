# Quantum Network

> Cryptographically fragmented distributed storage of data records across geographically and jurisdictionally separated network nodes.

A two-layer fragmentation protocol that splits both an encryption key and the encrypted payload into independent shares, then distributes the resulting share pairs over three storage nodes in separate jurisdictions. Reconstruction requires the prescribed combination of all ciphertext shares and the required key shares; compromise of a single node — or any insufficient subset — leaves information-theoretically insufficient data to recover the original record.

**Status:** Patent filing v1.0 — Charles Doest. Phase-1 internal testbed validation passed (2026-05-17).

---

## Contents

| Path | Description |
| --- | --- |
| [`docs/patent.md`](docs/patent.md) | Full patent specification (§1–§16: technical field, claims, drawings). |
| [`docs/testbed-specs.md`](docs/testbed-specs.md) | Node configuration of the 3-node phase-1 testbed (fsn / nbg / hel). |
| [`docs/test-execution.md`](docs/test-execution.md) | Step-by-step test procedure, commands, expected outcomes. |
| [`docs/validation-evidence.md`](docs/validation-evidence.md) | Targeted phase-1 validation evidence with acceptance criteria. |
| [`figures/`](figures/) | 10 architecture and process diagrams (embedded in the patent). |
| [`src/`](src/) | Core implementation modules of the tested embodiment. |
| [`evidence/phase1-20260517T212411Z/`](evidence/phase1-20260517T212411Z/) | Raw evidence files from the phase-1 run. |

---

## How it works

1. **Canonicalize** — the data record is serialized to a fixed binary payload.
2. **Encrypt** — payload is encrypted with `ChaCha20-Poly1305` (AEAD) under a per-record key K and nonce.
3. **Split the key** — K is split into n shares via a k-out-of-n threshold scheme.
4. **Split the ciphertext** — independently split via n-out-of-n XOR sharing.
5. **Compose share pairs** — each storage node receives exactly one key share and one ciphertext share.
6. **Distribute** — share pairs are transported over separate secure connections to geographically and jurisdictionally separated nodes.
7. **Reconstruct** — only possible with all required ciphertext shares **and** at least k key shares; verified by AEAD integrity check.
8. **Audit** — every split/recombine emits an append-only, hash-only audit event with no plaintext.

See [`docs/patent.md`](docs/patent.md) for the full technical description, definitions and claims.

## Source code modules

| Module | Role |
| --- | --- |
| [`src/split.py`](src/split.py) | Encrypts payload and splits into 3-of-3 share pairs. |
| [`src/recombine.py`](src/recombine.py) | Joins shares, decrypts, verifies payload hash. |
| [`src/types.py`](src/types.py) | Data models for share pairs and fragment metadata. |
| [`src/transport.py`](src/transport.py) | HTTP client for storing, retrieving, deleting share pairs. |
| [`src/server.py`](src/server.py) | Fragnode FastAPI service (per-node). |
| [`src/storage.py`](src/storage.py) | SQLite share storage layer (per-node). |
| [`src/quantum_network_phase1_evidence_runner.py`](src/quantum_network_phase1_evidence_runner.py) | Phase-1 evidence runner: drives tests and writes evidence files. |

## Phase-1 testbed

Three nodes in two jurisdictions, connected via WireGuard:

| Node | Location | Role |
| --- | --- | --- |
| `fsn` | Falkenstein, Germany | Main server + local fragnode |
| `nbg` | Nuremberg, Germany | Remote fragnode |
| `hel` | Helsinki, Finland | Remote fragnode |

Run the evidence runner from the main server:

```bash
PYTHONPATH=/opt/pharmacy/repo python3 tools/quantum_network_phase1_evidence_runner.py
```

Phase-1 run on 2026-05-17 reported both `fragment-roundtrip` and `3node-smoke` as **PASSED**. See [`evidence/phase1-20260517T212411Z/summary-report.md`](evidence/phase1-20260517T212411Z/summary-report.md) for details.

---

## License

See [LICENSE](LICENSE). Patent pending — all rights reserved on the specification text and claims.
