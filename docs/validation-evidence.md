# Quantum Network Phase 1 Validation Evidence Document

Targeted evidence document for the phase-1 validation of the quantum-network embodiment

| **Document type** | Project-targeted validation evidence document |
| --- | --- |
| **Subject** | Quantum Network - context fragmentation across a 3-node testbed |
| **Phase** | Phase 1: internal testbed validation |
| **Underlying node configuration** | [testbed-specs.md](testbed-specs.md) |
| **Test execution** | [test-execution.md](test-execution.md) |

## 1. Purpose and scope

This document bundles the concrete phase-1 evidence for the quantum-network embodiment and describes, in a self-contained manner, the test setup used, the tested implementation components, the executed tests and the associated evidence files.

The scope is limited to internal phase-1 testbed validation. External validations, formal pentests, independent cryptographic audits and further k-of-n/PQC/HSM validation fall outside this document and can be added as follow-up validation.

## 2. Validation question

The phase-1 validation tests whether a synthetic payload in a 3-node testbed can be encrypted, split into three 3-out-of-3 share pairs, distributed across separate fragnodes, retrieved, recombined and validated without including plaintext or bearer tokens in the evidence files.

| **Component** | **Phase-1 test** |
| --- | --- |
| Fragmentation | The payload is encrypted and split into three share pairs for fsn, nbg and hel. |
| Storage | Each share pair is stored via a fragnode API on the assigned node. |
| Retrieval | The three share pairs are retrieved from the fragnodes via authenticated retrieval. |
| Recombination | The retrieved share pairs are recombined locally and decrypted. |
| Hash validation | The SHA-256 hash of the recombined payload matches the original payload hash. |
| Evidence hygiene | No raw payload data and no bearer tokens are recorded in evidence files. |

## 3. Test setup

| **Node** | **Endpoint** | **Role in phase-1 testbed** |
| --- | --- | --- |
| fsn | http://10.100.0.1:8000 | Main server / local fragnode; initiates tests, performs fragmentation and recombination, and retains the fsn share pair locally. |
| nbg | http://10.100.0.2:8000 | Remote fragnode for storage and retrieval of the nbg share pair. |
| hel | http://10.100.0.3:8000 | Remote fragnode for storage and retrieval of the hel share pair. |

The concrete node configuration is separately recorded in [testbed-specs.md](testbed-specs.md). That document contains the node names, roles, WireGuard/fragnode endpoints, platform information and health status of the three nodes.

## 4. Implementation components

All modules listed below have been built by the applicant within the pharmacy-app codebase.

| **Component** | **Project-relative path** | **Evidence significance** |
| --- | --- | --- |
| evidence_runner.py | tools/quantum_network_phase1_evidence_runner.py | Starts the phase-1 tests, collects results and writes evidence files. |
| split.py | pharmacy/fragment/split.py | Encrypts a synthetic payload and splits key and ciphertext material into three 3-out-of-3 share pairs. |
| recombine.py | pharmacy/fragment/recombine.py | Joins retrieved share pairs, performs decryption and verifies that the reconstructed result matches the original payload. |
| types.py | pharmacy/fragment/types.py | Contains the data models for share pair content and fragment metadata, including fragment id, share index, node name, nonce, AAD and payload sizes. |
| transport.py | pharmacy/fragment/transport.py | HTTP client module that sends created share pairs to the assigned fragnodes, retrieves share pairs from fragnodes and deletes test share pairs via the Fragnode FastAPI services. |
| server.py | fragnode/server.py | Fragnode FastAPI service on each fragnode that handles storage, retrieval and deletion requests for share pairs. |
| storage.py | fragnode/storage.py | SQLite storage layer on each fragnode in which share pairs are retained locally, together with integrity hash, size, storage moment and access information. |

## 5. Executed phase-1 tests

| **Test** | **What is validated** | **Status** |
| --- | --- | --- |
| fragment-roundtrip | Local split/recombine roundtrip: three share pairs are created and recombined, after which the same payload hash is established. | passed |
| 3node-smoke | End-to-end storage, retrieval, recombination, hash validation and cleanup within the 3-node mesh testbed. | passed |

The tests are executed with:

```bash
PYTHONPATH=/opt/pharmacy/repo python3 tools/quantum_network_phase1_evidence_runner.py
```

In the run executed by the user on 17 May 2026, the runner reported two successful tests and wrote the evidence to the run directory `quantum-network-phase1-20260517T212411Z`.

## 6. Evidence files

| **File or directory** | **Content / evidence function** |
| --- | --- |
| run-context.json | Run id, host, platform, Python version, git status, node configuration and hygiene flags. |
| events.jsonl | Chronological event log of run_started, test_completed and run_completed events. |
| summary.json | Machine-readable summary with overall status, test statuses, durations and payload hash. |
| summary-report.md | Readable summary of run, tests, nodes, evidence hygiene and observations. |
| fragment-roundtrip/result.json | Result of the local fragmentation and recombination test. |
| 3node-smoke/result.json | Result of the end-to-end 3-node storage, retrieval, recombination and cleanup test. |

| **Item** | **Value** |
| --- | --- |
| Evidence root | `/opt/pharmacy/repo/docs/02-validation/evidence/quantum-network-phase1` |
| Run executed by user | `quantum-network-phase1-20260517T212411Z` |
| Locally known earlier run | `docs/02-validation/evidence/quantum-network-phase1/quantum-network-phase1-20260517T212411Z` |

## 7. Acceptance criteria and outcome

| **Acceptance criterion** | **Outcome** |
| --- | --- |
| Three share pairs are created. | Met |
| Share pairs can be recombined. | Met |
| Recombined payload hash equals original payload hash. | Met |
| All three fragnodes accept authenticated requests. | Met |
| 3-node storage and retrieval succeed. | Met |
| Cleanup via DELETE succeeds. | Met |
| No raw payload or bearer tokens in evidence. | Met |

## 8. Limitations and follow-up validation

The phase-1 test proves the operation of the concrete testbed implementation, but is not a complete external security audit. The test uses synthetic payloads and internal test nodes. The current phase-1 validation underpins the implementation status and reproducible operation, but leaves room for follow-up validation by external parties.

| **Subject** | **Follow-up validation** |
| --- | --- |
| Cryptographic review | Independent review of algorithm choice, key handling and share construction. |
| Security/pentest | External test of fragnode API, authentication, network access and storage hardening. |
| Extension k-of-n | Validation of variants with threshold reconstruction if added to the implementation. |
| PQC/HSM | Validation of any post-quantum key exchange or HSM integration in later phases. |

## 9. Conclusion

**Phase-1 conclusion**

For the quantum-network embodiment, a concrete phase-1 testbed implementation is in place and has been tested. The available evidence shows that fragmentation, distribution to three fragnodes, retrieval, recombination, hash validation and evidence hygiene within the 3-node testbed have been carried out successfully. This document can therefore serve as a targeted validation evidence document for the quantum-network embodiment.