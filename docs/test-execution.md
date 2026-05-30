# Quantum Network Phase 1 Test execution

Internal evidence run for context fragmentation within the 3-node testbed

| **Field** | **Value** |
| --- | --- |
| Run ID | quantum-network-phase1-20260517T212411Z |
| Run status | PASSED |
| Executed on | 2026-05-17T21:24:11Z |
| Host | Ubuntu-2204-jammy-amd64-base |
| Repository root | /opt/pharmacy/repo |
| Evidence directory | docs/02-validation/evidence/quantum-network-phase1/quantum-network-phase1-20260517T212411Z |

## 1. Purpose

This document describes the execution of the two internal quantum-network phase-1 tests. The tests verify the local fragmentation/recombination and the end-to-end storage, retrieval, recombination, hash validation and cleanup across three fragnodes.

| **Test** | **Type** | **Purpose** |
| --- | --- | --- |
| fragment-roundtrip | Local test | Verifies that a synthetic payload can be locally fragmented and recombined. |
| 3node-smoke | 3-node end-to-end test | Verifies storage, retrieval, recombination, hash validation and cleanup across fsn, nbg and hel. |

## 2. Sources and security rules

| **Source** | **Path** |
| --- | --- |
| Evidence runner | tools/quantum_network_phase1_evidence_runner.py |
| New evidence run | docs/02-validation/evidence/quantum-network-phase1/quantum-network-phase1-20260517T212411Z |

No bearer tokens, private keys, passwords or other secrets are included in this document.

No real sensitive data or raw source data is stored in the evidence.

Payload evidence is recorded via SHA-256 hashes and not via raw payload content.

## 3. Test 1 - fragment-roundtrip

This test executes the complete split/recombine roundtrip locally, without network traffic to the fragnodes.

A synthetic prescription payload is created.

The payload is canonically converted to bytes using JSON serialization.

A SHA-256 hash is computed of the original payload.

A random ChaCha20-Poly1305 key and nonce are generated.

The payload is encrypted with ChaCha20-Poly1305.

The ciphertext is split via XOR 3-of-3 into three ciphertext shares.

The encryption key is split via XOR 3-of-3 into three key shares.

Fragment metadata is created, including fragment_id, nonce, aad, payload sizes and node names.

The three shares are recombined locally via XOR.

The ciphertext is decrypted and the SHA-256 hash of the result is compared to the original hash.

## 4. Test 2 - 3node-smoke

This test executes the complete 3-node flow across fsn, nbg and hel.

| **Phase** | **Step** | **Expected check** |
| --- | --- | --- |
| Fragmentation | Create synthetic payload, encrypt payload and create three share pairs. | Three shares and metadata have been created. |
| Storage | Store share 1, 2 and 3 via HTTP POST on fsn, nbg and hel. | All POST requests return HTTP 201. |
| Retrieval | Retrieve the three shares via HTTP GET from fsn, nbg and hel. | All GET requests return HTTP 200. |
| Recombination | Decode shares, recombine key and ciphertext and decrypt the payload. | The recombined hash equals the plaintext hash. |
| Cleanup | Delete the test shares via HTTP DELETE on all three nodes. | All DELETE requests return HTTP 200. |

**Test-2: 3node-smoke (3 nodes)**

1. A synthetic prescription payload is created.

2. The payload is canonically converted to bytes using JSON serialization.

3. A SHA-256 hash is computed of the original payload.

4. The payload is encrypted locally with `ChaCha20-Poly1305`.

5. The ciphertext is split via XOR 3-of-3 into three ciphertext shares.

6. The encryption key is split via XOR 3-of-3 into three key shares.

7. Fragment metadata is created, including `fragment_id`, `nonce`, `aad`, plaintext size, ciphertext size and node names.

8. For each node, one share is encoded as a binary blob: `key_part + ciphertext_part`.

9. Share 1 is stored via HTTP POST on `fsn` (`10.100.0.1`).

10. Share 2 is stored via HTTP POST on `nbg` (`10.100.0.2`).

11. Share 3 is stored via HTTP POST on `hel` (`10.100.0.3`).

12. Each POST uses bearer-token authentication.

13. The test verifies that all storage requests return HTTP `201`.

14. The test stores per storage request the SHA-256 hash of the share sent.

15. The test stores per storage response the `integrity_hash` from the fragnode.

16. Then the test retrieves share 1 via HTTP GET from `fsn`.

17. Then the test retrieves share 2 via HTTP GET from `nbg`.

18. Then the test retrieves share 3 via HTTP GET from `hel`.

19. Each GET uses bearer-token authentication.

20. The test verifies that all retrieval requests return HTTP `200`.

21. The test reads per retrieval the response headers, including `X-Integrity-Hash` and `X-Size-Bytes`.

22. The retrieved binary blobs are decoded into key share and ciphertext share.

23. The three key shares are recombined locally via XOR into the encryption key.

24. The three ciphertext shares are recombined locally via XOR into the ciphertext.

25. The ciphertext is decrypted locally with `ChaCha20-Poly1305`.

26. A SHA-256 hash is computed of the recombined payload.

27. The test compares the original payload hash with the recombined payload hash.

28. Then the test deletes the test share on `fsn` via HTTP DELETE.

29. Then the test deletes the test share on `nbg` via HTTP DELETE.

30. Then the test deletes the test share on `hel` via HTTP DELETE.

31. Each DELETE uses bearer-token authentication.

32. The test verifies that all delete requests return HTTP `200`.

## 5. Login and repository root

The test is executed from the main server.

```bash
ssh <user>@<main-server>
cd /opt/pharmacy/repo
ls
```

| **Directory/file** | **Explanation** |
| --- | --- |
| CHANGELOG.md | Development history of the pharmacy-app codebase. |
| compose | Docker Compose and deployment configuration for services and secrets. |
| docs | Project documentation, ADRs, architecture documentation, evidence and validation documentation. |
| fragnode | FastAPI service for fragment storage, retrieval and delete operations. |
| LICENSE | License of the codebase. |
| pharmacy | Main package with application logic, including pharmacy/fragment/. |
| pyproject.toml | Python project configuration, dependencies and test configuration. |
| README.md | Starting documentation of the project. |
| tests | Pytest test files. |
| tools | Scripts for evidence generation and validation, including the Quantum Network evidence runner. |
| vendor | Bundled dependency code or integrations. |

## 6. Node health check

```bash
for ip in 10.100.0.1 10.100.0.2 10.100.0.3; do
  echo "--- $ip"
  curl -fsS --max-time 5 "http://$ip:8000/health"
  echo
done
```

| **Node** | **Endpoint** | **Actual outcome** | **Conclusion** |
| --- | --- | --- | --- |
| fsn | 10.100.0.1 | {"status":"ok","service":"fragnode","version":"0.1.0"} | Reachable |
| nbg | 10.100.0.2 | {"status":"ok","service":"fragnode","version":"0.1.0"} | Reachable |
| hel | 10.100.0.3 | {"status":"ok","service":"fragnode","version":"0.1.0"} | Reachable |

Conclusion: all three fragnodes are reachable from the main server.

## 7. Token pre-check

The per-node bearer-token variables are loaded from a root-only environment file. The token values are not displayed, not logged and not included in this document.

```bash
. /root/.quantum-network-fragnode-tokens.env
```

Check whether the variables are loaded:

```bash
test -n "$FRAGNODE_TOKEN_FSN" && echo "FRAGNODE_TOKEN_FSN loaded" || echo "FRAGNODE_TOKEN_FSN missing"
test -n "$FRAGNODE_TOKEN_NBG" && echo "FRAGNODE_TOKEN_NBG loaded" || echo "FRAGNODE_TOKEN_NBG missing"
test -n "$FRAGNODE_TOKEN_HEL" && echo "FRAGNODE_TOKEN_HEL loaded" || echo "FRAGNODE_TOKEN_HEL missing"
```

| **Variable** | **Outcome** |
| --- | --- |
| FRAGNODE_TOKEN_FSN | loaded |
| FRAGNODE_TOKEN_NBG | loaded |
| FRAGNODE_TOKEN_HEL | loaded |

Check whether the fragnodes accept the bearer-token authentication:

```bash
for ip in 10.100.0.1 10.100.0.2 10.100.0.3; do
  case "$ip" in
    10.100.0.1) token="$FRAGNODE_TOKEN_FSN" ;;
    10.100.0.2) token="$FRAGNODE_TOKEN_NBG" ;;
    10.100.0.3) token="$FRAGNODE_TOKEN_HEL" ;;
  esac

  code=$(curl -sS -o /dev/null -w "%{http_code}" \
    --max-time 5 \
    -H "Authorization: Bearer $token" \
    "http://$ip:8000/shares/nonexistent-quantum-network-precheck?actor=quantum-network-phase1-precheck")

  echo "$ip $code"
done
```

| **Endpoint** | **HTTP status** | **Interpretation** |
| --- | --- | --- |
| 10.100.0.1 | 404 | Authentication accepted; the deliberately non-existent share does not exist. |
| 10.100.0.2 | 404 | Authentication accepted; the deliberately non-existent share does not exist. |
| 10.100.0.3 | 404 | Authentication accepted; the deliberately non-existent share does not exist. |

Conclusion: all three per-node bearer-token variables are loaded and accepted by the respective fragnodes.

## 8. Execution of test 1 and test 2

The two tests are executed from the repository root with:

```bash
PYTHONPATH=/opt/pharmacy/repo python3 tools/quantum_network_phase1_evidence_runner.py
```

| **Event** | **Status** | **Duration** | **Remark** |
| --- | --- | --- | --- |
| fragment-roundtrip | passed | 0.78 ms | Local split/recombine roundtrip succeeded. |
| 3node-smoke | passed | 137.413 ms | 3-node smoke test across fsn, nbg and hel succeeded. |
| run_completed | passed | - | Evidence written to the new run directory. |

## 9. Evidence

The test results are written to:

/opt/pharmacy/repo/docs/02-validation/evidence/quantum-network-phase1

A new directory is created there per test run with the form:

quantum-network-phase1-YYYYMMDDTHHMMSSZ

| **File or directory** | **Type** | **Explanation** |
| --- | --- | --- |
| run-context.json | Root file | Context of the run: host, platform, Python version, git info and node overview. |
| events.jsonl | Root file | Chronological event log of run_started, test_completed and run_completed. |
| summary.json | Root file | Machine-readable summary of run status, test statuses, durations and hygiene flags. |
| summary-report.md | Root file | Human-readable Markdown report with key information. |
| fragment-roundtrip/result.json | Test-specific file | Evidence of test 1: local split/recombine roundtrip. |
| 3node-smoke/result.json | Test-specific file | Evidence of test 2: 3-node end-to-end smoke test. |

*Relationship between the files: summary.json references both tests; events.jsonl records the order; the result.json files contain the details per test; summary-report.md is intended for human review.*

## 10. Explanation of root files

### 10.1 run-context.json

| **Component** | **Example value** | **Explanation** |
| --- | --- | --- |
| run_id | quantum-network-phase1-20260517T212411Z | Unique identification of this test run. |
| collected_at | 2026-05-17T21:24:11.463037+00:00 | UTC time at which the run context was collected. |
| Host | Ubuntu-2204-jammy-amd64-base | Server on which the evidence run was executed. |
| Platform | Linux-5.15.0-164-generic-x86_64-with-glibc2.35 | Operating system, kernel and platform information. |
| Python | 3.10.12 | Python version with which the runner was executed. |
| git.commit | 27c4d4b741fb17c3f04914e1103eae062e2b8dca | Git commit hash of the tested codebase. |
| git.branch | main | Git branch on which the test run was executed. |
| git.status_short | ?? docs/02-validation/; ?? tools/ | Short git status; ?? indicates untracked files or directories. |
| Nodes | fsn, nbg, hel | Node overview with name, endpoint and role. |
| raw_patient_data_logged | false | No raw patient data or payload included in evidence. |
| secrets_logged | false | No secrets such as bearer tokens included in evidence. |

### 10.2 events.jsonl

| **Component** | **Example value** | **Event** | **Explanation** |
| --- | --- | --- | --- |
| event_type | run_started | line 1 | Indicates that the test run has been started. |
| plaintext_sha256 | 2f436c33f92dd40fab861... | line 1 | SHA-256 hash of the synthetic test payload. |
| plaintext_size | 340 | line 1 | Size of the synthetic test payload in bytes. |
| run_id | quantum-network-phase1-20260517T212411Z | line 1 | Unique identification of the test run. |
| Timestamp | 2026-05-17T21:24:11.469579+00:00 | line 1 | UTC time at which the run was started. |
| duration_ms | 0.78 | line 2 | Execution time of test 1 in milliseconds. |
| event_type | test_completed | line 2 | Indicates that a test has been completed. |
| Status | passed | line 2 | Result of test 1. |
| test_id | fragment-roundtrip | line 2 | Name of test 1. |
| duration_ms | 137.413 | line 3 | Execution time of test 2 in milliseconds. |
| test_id | 3node-smoke | line 3 | Name of test 2. |

### 10.3 summary.json

| **Component** | **Example value** | **Explanation** |
| --- | --- | --- |
| run_id | quantum-network-phase1-20260517T212411Z | Unique identification of this test run. |
| Status | passed | Final status of the complete run. |
| tests[0].id | fragment-roundtrip | Name of the first test. |
| tests[0].status | passed | Status of test 1. |
| tests[0].duration_ms | 0.78 | Execution time of test 1 in milliseconds. |
| tests[1].id | 3node-smoke | Name of the second test. |
| tests[1].status | passed | Status of test 2. |
| tests[1].duration_ms | 137.413 | Execution time of test 2 in milliseconds. |
| evidence_dir | docs/02-validation/evidence/quantum-network-phase1/quantum-network-phase1-20260517T212411Z | Relative path to the evidence directory. |
| plaintext_sha256 | 2f436c33f92dd40fab861... | SHA-256 hash of the synthetic test payload. |
| raw_patient_data_logged | false | No raw patient data or payload included in evidence. |
| secrets_logged | false | No secrets included in evidence. |

### 10.4 summary-report.md

| **Component** | **Example value** | **Explanation** |
| --- | --- | --- |
| Title | Quantum Network Phase 1 Internal Evidence Run | Name of the report. |
| Run ID | quantum-network-phase1-20260517T212411Z | Unique identification of this test run. |
| Status | PASSED | Final status of the complete run. |
| Collected at | 2026-05-17T21:24:11.463037+00:00 | UTC time at which the run context was collected. |
| Host | Ubuntu-2204-jammy-amd64-base | Server on which the evidence run was executed. |
| Git commit | 27c4d4b741fb17c3f04914e1103ea... | Git commit hash of the tested codebase. |
| Fragment split + recombine roundtrip | passed, 0.78 ms, fragment-roundtrip/result.json | First test and reference to the test evidence. |
| 3-node mesh end-to-end smoke | passed, 137.413 ms, 3node-smoke/result.json | Second test and reference to the test evidence. |
| Nodes | fsn, nbg, hel | Overview of the three fragnodes. |
| Evidence hygiene | raw payload false; bearer tokens false | Confirms that no raw payload or secrets were logged. |
| Observation | actor=quantum-network-phase1-test | The live fragnode API requires an actor query parameter. |

By using the actor parameter, the API can record which user, test, agent or workflow performs a storage, retrieval or delete action.

## 11. Explanation of test-specific files

### 11.1 fragment-roundtrip/result.json

| **Component** | **Example value** | **Explanation** |
| --- | --- | --- |
| test_id | fragment-roundtrip | Unique name of the test. |
| Name | Fragment split + recombine roundtrip | Readable name of the test. |
| Status | passed | The local split/recombine test succeeded. |
| duration_ms | 0.78 | Execution time in milliseconds. |
| plaintext_sha256 | 2f436c33f92dd40fab861... | Hash of the original synthetic payload. |
| recombined_sha256 | 2f436c33f92dd40fab861... | Hash of the recombined payload; equal to plaintext_sha256. |
| metadata.fragment_id | ddf81eb5-efbe-4a0e-afe2-db8092300784 | The fragment_id is the joint identifier by which the related parts of one fragmented data record are designated. |
| metadata.nonce_b64 | GawCAtn2SyyZryGE | Base64 representation of the nonce. |
| metadata.aad_b64 | cXVhbnR1bS1uZXR3b3JrLXBoYXNlMQ== | Base64 representation of additional authenticated data. |
| metadata.plaintext_size | 340 | Size of the original payload in bytes. |
| metadata.ciphertext_size | 356 | Size of the ciphertext including authentication tag. |
| metadata.node_names | fsn, nbg, hel | Logical node names for which shares have been created. |

A **nonce** or **initialization vector** is understood to mean: a unique technical value that is used per encryption operation or per data record, so that the same content does not always produce the same encrypted result. In evidence files, a nonce can be represented in Base64 form, so that the binary value can be recorded readably and reproducibly in text files.

**associated data**, also referred to as **AAD** or Additional Authenticated Data, is understood to mean: metadata that need not be secret, but must be cryptographically protected against modification. In AEAD encryption, this metadata is not encrypted, but is included in the integrity verification.

| **Share** | **Node** | **Index** | **Key part** | **Ciphertext part** | **Share hash** |
| --- | --- | --- | --- | --- | --- |
| #1 | Fsn | 0 | 32 bytes | 356 bytes | 37b71c198f39f865... |
| #2 | Nbg | 1 | 32 bytes | 356 bytes | 7a8df4aa1b4b74eb... |
| #3 | Hel | 2 | 32 bytes | 356 bytes | 01d857b65e61a8c8... |

| **Assertion** | **Value** | **Explanation** |
| --- | --- | --- |
| recombined_equals_original | true | The recombined payload equals the original payload. |
| three_shares_created | true | Exactly three shares have been created. |
| key_share_size_32_bytes | true | Each key share is 32 bytes in size. |
| ciphertext_share_size_matches_metadata | true | Each ciphertext share has the size given in the metadata. |

### 11.2 3node-smoke/result.json

| **Component** | **Example value** | **Explanation** |
| --- | --- | --- |
| test_id | 3node-smoke | Unique name of the second test. |
| Name | 3-node mesh end-to-end smoke | Readable name of the test. |
| Status | passed | The 3-node smoke test succeeded. |
| duration_ms | 137.413 | Total execution time in milliseconds. |
| plaintext_sha256 | 2f436c33...75c10b51 | Hash of the original synthetic payload. |
| recombined_sha256 | 2f436c33...75c10b51 | Hash of the recombined payload; equal to plaintext_sha256. |
| metadata.fragment_id | 201f15e0-3d28-4958-adf2-dd3332fc67e8 | The fragment_id is the joint identifier by which the related parts of one fragmented data record are designated. |
| metadata.ciphertext_size | 356 | Size of the ciphertext including authentication tag. |
| metadata.node_names | fsn, nbg, hel | Nodes for which shares have been created. |

| **Node** | **Endpoint** | **Role** |
| --- | --- | --- |
| fsn | http://10.100.0.1:8000 | local fragnode on main server |
| nbg | http://10.100.0.2:8000 | pharmacy fragnode |
| hel | http://10.100.0.3:8000 | pharmacy fragnode |

| **Node** | **Store HTTP** | **Store duration** | **Share hash** | **Integrity hash** | **Size** |
| --- | --- | --- | --- | --- | --- |
| Fsn | 201 | 3.378 ms | 7b5f85fe...39d46b3c | 7b5f85fe...39d46b3c | 388 |
| Nbg | 201 | 12.204 ms | 55a056f4...c4379fa0 | 55a056f4...c4379fa0 | 388 |
| Hel | 201 | 64.314 ms | f0224b21...7d9bf6f7 | f0224b21...7d9bf6f7 | 388 |

| **Node** | **Retrieve HTTP** | **Retrieve duration** | **Retrieved hash** | **X-Integrity-Hash** | **Decoded sizes** |
| --- | --- | --- | --- | --- | --- |
| Fsn | 200 | 8.207 ms | 7b5f85fe...39d46b3c | 7b5f85fe...39d46b3c | key 32; ct 356 |
| Nbg | 200 | 10.432 ms | 55a056f4...c4379fa0 | 55a056f4...c4379fa0 | key 32; ct 356 |
| Hel | 200 | 37.975 ms | f0224b21...7d9bf6f7 | f0224b21...7d9bf6f7 | key 32; ct 356 |

| **Node** | **Delete HTTP** | **Explanation** |
| --- | --- | --- |
| Fsn | 200 | Test share successfully deleted. |
| Nbg | 200 | Test share successfully deleted. |
| Hel | 200 | Test share successfully deleted. |

| **Assertion** | **Value** | **Explanation** |
| --- | --- | --- |
| all_store_http_201 | true | All three storage requests were successful. |
| all_retrieve_http_200 | true | All three retrieval requests were successful. |
| recombined_equals_original | true | The recombined payload equals the original payload. |
| all_delete_http_200 | true | All three delete requests were successful. |

The live fragnode API requires an actor query parameter on authenticated endpoints.

No raw prescription payload and no bearer token is written to evidence files.

## 12. Conclusion

Both internal quantum-network phase-1 tests have been executed successfully. The local fragmentation/recombination test and the 3-node mesh smoke test both succeeded. The evidence demonstrates that the current phase-1 implementation operationally executes the core mechanism of 3-out-of-3 context fragmentation within the 3-node testbed. This internal evidence does not replace later external validations, such as independent entropy and mutual-information measurements, red-team validation, formal verification, HSM validation, PQC-TLS validation and load/performance tests.