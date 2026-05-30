"""Quantum Network phase-1 evidence runner.

Runs the two internal Quantum Network phase-1 validation checks:
1. Fragment split + recombine roundtrip
2. 3-node mesh end-to-end smoke over live fragnodes

The runner writes evidence files with hashes, durations and node responses.
It never writes raw prescription payloads or bearer tokens to evidence.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import platform
import socket
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx

from pharmacy.fragment.recombine import recombine
from pharmacy.fragment.split import KEY_BYTES, split
from pharmacy.fragment.types import FragmentMetadata, Share


DEFAULT_NODES = [
    {
        "name": "fsn",
        "base_url": "http://10.100.0.1:8000",
        "role": "local fragnode on main server",
        "token_env": "FRAGNODE_TOKEN_FSN",
    },
    {
        "name": "nbg",
        "base_url": "http://10.100.0.2:8000",
        "role": "pharmacy fragnode",
        "token_env": "FRAGNODE_TOKEN_NBG",
    },
    {
        "name": "hel",
        "base_url": "http://10.100.0.3:8000",
        "role": "pharmacy fragnode",
        "token_env": "FRAGNODE_TOKEN_HEL",
    },
]


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def run_git(args: list[str]) -> str:
    try:
        return subprocess.check_output(args, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return ""


def git_info() -> dict[str, str]:
    return {
        "commit": run_git(["git", "rev-parse", "HEAD"]),
        "branch": run_git(["git", "branch", "--show-current"]),
        "status_short": run_git(["git", "status", "--short"]),
    }


def encode_share(share: Share) -> bytes:
    return bytes(share.key_part) + bytes(share.ciphertext_part)


def decode_share(node_name: str, share_index: int, data: bytes) -> Share:
    if len(data) < KEY_BYTES + 1:
        raise ValueError(f"share too short: {len(data)}")
    return Share(
        node_name=node_name,
        share_index=share_index,
        key_part=data[:KEY_BYTES],
        ciphertext_part=data[KEY_BYTES:],
    )


def metadata_to_evidence(metadata: FragmentMetadata) -> dict[str, Any]:
    return {
        "fragment_id": metadata.fragment_id,
        "nonce_b64": base64.b64encode(metadata.nonce).decode("ascii"),
        "aad_b64": base64.b64encode(metadata.aad).decode("ascii"),
        "plaintext_size": metadata.plaintext_size,
        "ciphertext_size": metadata.ciphertext_size,
        "node_names": list(metadata.node_names),
    }


def node_evidence(nodes: list[dict[str, str]]) -> list[dict[str, str]]:
    return [{k: v for k, v in node.items() if k != "token_env"} for node in nodes]


def token_for(node: dict[str, str]) -> str:
    token = os.environ.get(node["token_env"]) or os.environ.get("FRAGNODE_TOKEN", "")
    if len(token) < 32:
        raise SystemExit(f"{node['token_env']} missing or too short")
    return token


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Quantum Network phase-1 evidence tests")
    parser.add_argument(
        "--base-dir",
        default="docs/02-validation/evidence/quantum-network-phase1",
        help="Base evidence directory relative to the repository root",
    )
    parser.add_argument("--actor", default="quantum-network-phase1-test")
    parser.add_argument("--timeout", type=float, default=10.0)
    args = parser.parse_args()

    run_id = datetime.now(timezone.utc).strftime("quantum-network-phase1-%Y%m%dT%H%M%SZ")
    run_dir = Path(args.base_dir) / run_id
    round_dir = run_dir / "fragment-roundtrip"
    mesh_dir = run_dir / "3node-smoke"
    round_dir.mkdir(parents=True, exist_ok=True)
    mesh_dir.mkdir(parents=True, exist_ok=True)
    events: list[dict[str, Any]] = []

    def record(event_type: str, **data: Any) -> None:
        entry = {"timestamp": now(), "event_type": event_type, **data}
        events.append(entry)
        print(json.dumps(entry, ensure_ascii=False, sort_keys=True))

    receipt = {
        "schema": "ai-native.pharmacy.synthetic-prescription.v1",
        "test_case": "quantum-network-phase1-roundtrip-and-3node-smoke",
        "run_id": run_id,
        "prescription_id": "SYN-QNET-0001",
        "patient_ref": "synthetic-patient-alpha",
        "medication": "amoxicillin 500mg",
        "sig": "1 capsule 3 times daily for 7 days",
        "issued_at": "2026-05-11T00:00:00Z",
    }
    plaintext = json.dumps(receipt, sort_keys=True, separators=(",", ":")).encode("utf-8")
    plaintext_hash = sha256_bytes(plaintext)

    context = {
        "run_id": run_id,
        "collected_at": now(),
        "host": socket.gethostname(),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "git": git_info(),
        "nodes": node_evidence(DEFAULT_NODES),
        "raw_patient_data_logged": False,
        "secrets_logged": False,
    }
    write_json(run_dir / "run-context.json", context)
    record("run_started", run_id=run_id, plaintext_sha256=plaintext_hash, plaintext_size=len(plaintext))

    # Test 1: local split + recombine roundtrip.
    t0 = time.perf_counter()
    metadata, shares = split(plaintext, ("fsn", "nbg", "hel"), aad=b"quantum-network-phase1")
    result = recombine(metadata, shares)
    roundtrip_ms = (time.perf_counter() - t0) * 1000
    roundtrip_pass = result == plaintext
    roundtrip = {
        "test_id": "fragment-roundtrip",
        "name": "Fragment split + recombine roundtrip",
        "status": "passed" if roundtrip_pass else "failed",
        "duration_ms": round(roundtrip_ms, 3),
        "plaintext_sha256": plaintext_hash,
        "recombined_sha256": sha256_bytes(result),
        "metadata": metadata_to_evidence(metadata),
        "share_evidence": [
            {
                "node_name": share.node_name,
                "share_index": share.share_index,
                "key_part_size": len(share.key_part),
                "ciphertext_part_size": len(share.ciphertext_part),
                "encoded_share_sha256": sha256_bytes(encode_share(share)),
            }
            for share in shares
        ],
        "assertions": {
            "recombined_equals_original": roundtrip_pass,
            "three_shares_created": len(shares) == 3,
            "key_share_size_32_bytes": all(len(share.key_part) == 32 for share in shares),
            "ciphertext_share_size_matches_metadata": all(
                len(share.ciphertext_part) == metadata.ciphertext_size for share in shares
            ),
        },
    }
    write_json(round_dir / "result.json", roundtrip)
    record(
        "test_completed",
        test_id=roundtrip["test_id"],
        status=roundtrip["status"],
        duration_ms=roundtrip["duration_ms"],
    )
    if not roundtrip_pass:
        raise SystemExit("roundtrip failed")

    # Test 2: live 3-node mesh smoke.
    metadata2, shares2 = split(
        plaintext,
        ("fsn", "nbg", "hel"),
        aad=b"quantum-network-phase1-3node-smoke",
    )
    client = httpx.Client(timeout=args.timeout)
    actor = args.actor
    mesh_start = time.perf_counter()
    store_results: list[dict[str, Any]] = []
    retrieve_results: list[dict[str, Any]] = []
    delete_results: list[dict[str, Any]] = []

    try:
        for share, node in zip(shares2, DEFAULT_NODES, strict=True):
            blob = encode_share(share)
            url = f"{node['base_url']}/shares/{metadata2.fragment_id}?actor={actor}"
            headers = {
                "Authorization": f"Bearer {token_for(node)}",
                "Content-Type": "application/octet-stream",
            }
            t_node = time.perf_counter()
            response = client.post(url, content=blob, headers=headers)
            node_ms = (time.perf_counter() - t_node) * 1000
            store_results.append(
                {
                    "node_name": node["name"],
                    "base_url": node["base_url"],
                    "http_status": response.status_code,
                    "duration_ms": round(node_ms, 3),
                    "request_share_sha256": sha256_bytes(blob),
                    "response": response.json()
                    if response.headers.get("content-type", "").startswith("application/json")
                    else response.text[:200],
                }
            )
            response.raise_for_status()

        retrieved_shares: list[Share] = []
        for idx, node in enumerate(DEFAULT_NODES):
            url = f"{node['base_url']}/shares/{metadata2.fragment_id}?actor={actor}"
            auth_headers = {"Authorization": f"Bearer {token_for(node)}"}
            t_node = time.perf_counter()
            response = client.get(url, headers=auth_headers)
            node_ms = (time.perf_counter() - t_node) * 1000
            response.raise_for_status()
            share = decode_share(str(node["name"]), idx, response.content)
            retrieved_shares.append(share)
            retrieve_results.append(
                {
                    "node_name": node["name"],
                    "base_url": node["base_url"],
                    "http_status": response.status_code,
                    "duration_ms": round(node_ms, 3),
                    "retrieved_share_sha256": sha256_bytes(response.content),
                    "x_integrity_hash": response.headers.get("x-integrity-hash"),
                    "x_size_bytes": response.headers.get("x-size-bytes"),
                    "share_index": idx,
                    "decoded_key_part_size": len(share.key_part),
                    "decoded_ciphertext_part_size": len(share.ciphertext_part),
                }
            )

        recombined = recombine(metadata2, retrieved_shares)
        mesh_duration_ms = (time.perf_counter() - mesh_start) * 1000
        mesh_pass = recombined == plaintext

        for node in DEFAULT_NODES:
            url = f"{node['base_url']}/shares/{metadata2.fragment_id}?actor={actor}"
            auth_headers = {"Authorization": f"Bearer {token_for(node)}"}
            response = client.delete(url, headers=auth_headers)
            delete_results.append({"node_name": node["name"], "http_status": response.status_code})
    finally:
        client.close()

    mesh = {
        "test_id": "3node-smoke",
        "name": "3-node mesh end-to-end smoke",
        "status": "passed" if mesh_pass else "failed",
        "duration_ms": round(mesh_duration_ms, 3),
        "plaintext_sha256": plaintext_hash,
        "recombined_sha256": sha256_bytes(recombined),
        "metadata": metadata_to_evidence(metadata2),
        "nodes": node_evidence(DEFAULT_NODES),
        "store_results": store_results,
        "retrieve_results": retrieve_results,
        "delete_results": delete_results,
        "assertions": {
            "all_store_http_201": all(r["http_status"] == 201 for r in store_results),
            "all_retrieve_http_200": all(r["http_status"] == 200 for r in retrieve_results),
            "recombined_equals_original": mesh_pass,
            "all_delete_http_200": all(r["http_status"] == 200 for r in delete_results),
        },
        "observations": [
            "Current live fragnode API requires actor query parameter on authenticated endpoints; review separately.",
            "No raw prescription payload or bearer token is written to evidence files.",
        ],
    }
    write_json(mesh_dir / "result.json", mesh)
    record("test_completed", test_id=mesh["test_id"], status=mesh["status"], duration_ms=mesh["duration_ms"])
    if not mesh_pass:
        raise SystemExit("3-node smoke failed")

    summary = {
        "run_id": run_id,
        "status": "passed" if roundtrip_pass and mesh_pass else "failed",
        "tests": [
            {"id": roundtrip["test_id"], "status": roundtrip["status"], "duration_ms": roundtrip["duration_ms"]},
            {"id": mesh["test_id"], "status": mesh["status"], "duration_ms": mesh["duration_ms"]},
        ],
        "evidence_dir": str(run_dir),
        "plaintext_sha256": plaintext_hash,
        "raw_patient_data_logged": False,
        "secrets_logged": False,
    }
    write_json(run_dir / "summary.json", summary)

    report = f"""# Quantum Network Phase 1 Internal Evidence Run

Run ID: `{run_id}`
Status: **{summary['status'].upper()}**
Collected at: `{context['collected_at']}`
Host: `{context['host']}`
Git commit: `{context['git']['commit']}`

## Tests

| Test | Status | Duration | Evidence |
|---|---:|---:|---|
| Fragment split + recombine roundtrip | {roundtrip['status']} | {roundtrip['duration_ms']} ms | `fragment-roundtrip/result.json` |
| 3-node mesh end-to-end smoke | {mesh['status']} | {mesh['duration_ms']} ms | `3node-smoke/result.json` |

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

The live fragnode API currently requires an `actor` query parameter on authenticated endpoints. The smoke test used `actor={actor}`. This should be reviewed separately, but it did not block the mesh validation.
"""
    (run_dir / "summary-report.md").write_text(report, encoding="utf-8")

    with (run_dir / "events.jsonl").open("w", encoding="utf-8") as f:
        for event in events:
            f.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n")

    record("run_completed", run_id=run_id, status=summary["status"], evidence_dir=str(run_dir))
    print(f"EVIDENCE_DIR={run_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
