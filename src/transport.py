"""
Transport: distribute & collect shares from fragnode-servers over WireGuard mesh.

Encoding: elke share wordt verzonden als binary blob, format
    KEY_PART (32 bytes) || CIPHERTEXT_PART (variabele lengte)

Bij retrieval idem; we splitsen op exact byte 32 om beide delen terug te krijgen.

Authenticatie: Bearer-token per node (ADR-007 fase 1).
Toekomst (fase 2+): mTLS met PQC-TLS Kyber768 — vervangt Bearer-headers.
"""
from __future__ import annotations

import httpx

from .split import KEY_BYTES
from .types import FragmentMetadata, FragmentNode, Share


def _encode(share: Share) -> bytes:
    if len(share.key_part) != KEY_BYTES:
        raise ValueError(f"key_part must be {KEY_BYTES} bytes, got {len(share.key_part)}")
    return bytes(share.key_part) + bytes(share.ciphertext_part)


def _decode(node_name: str, share_index: int, data: bytes) -> Share:
    if len(data) < KEY_BYTES + 1:
        raise ValueError(f"share too short ({len(data)} bytes, need at least {KEY_BYTES + 1})")
    return Share(
        node_name=node_name,
        share_index=share_index,
        key_part=data[:KEY_BYTES],
        ciphertext_part=data[KEY_BYTES:],
    )


def _node_by_name(nodes: list[FragmentNode], name: str) -> FragmentNode:
    for n in nodes:
        if n.name == name:
            return n
    raise ValueError(f"no node named '{name}' in nodes list")


def distribute(
    metadata: FragmentMetadata,
    shares: list[Share],
    nodes: list[FragmentNode],
    timeout: float = 5.0,
) -> dict[str, dict[str, object]]:
    """Send each share to its target fragnode.

    Returns dict mapping node_name → server response (with integrity_hash).

    Raises:
        httpx.HTTPError: als een node onbereikbaar is of niet 201 terugstuurt
    """
    results: dict[str, dict[str, object]] = {}
    with httpx.Client(timeout=timeout) as client:
        for share in shares:
            node = _node_by_name(nodes, share.node_name)
            url = f"{node.base_url.rstrip('/')}/shares/{metadata.fragment_id}"
            blob = _encode(share)
            r = client.post(
                url,
                content=blob,
                headers={
                    "Authorization": f"Bearer {node.token}",
                    "Content-Type": "application/octet-stream",
                },
            )
            r.raise_for_status()
            results[share.node_name] = r.json()
    return results


def collect(
    metadata: FragmentMetadata,
    nodes: list[FragmentNode],
    timeout: float = 5.0,
) -> list[Share]:
    """Fetch all 3 shares back from the fragnodes.

    Returns list[Share] in input order; recombine() sorts internally so order is irrelevant.
    """
    shares: list[Share] = []
    with httpx.Client(timeout=timeout) as client:
        for idx, name in enumerate(metadata.node_names):
            node = _node_by_name(nodes, name)
            url = f"{node.base_url.rstrip('/')}/shares/{metadata.fragment_id}"
            r = client.get(url, headers={"Authorization": f"Bearer {node.token}"})
            r.raise_for_status()
            shares.append(_decode(name, idx, r.content))
    return shares


def delete_all(
    metadata: FragmentMetadata,
    nodes: list[FragmentNode],
    timeout: float = 5.0,
) -> dict[str, bool]:
    """Best-effort delete on all 3 nodes. Returns dict[node_name -> success]."""
    results: dict[str, bool] = {}
    with httpx.Client(timeout=timeout) as client:
        for name in metadata.node_names:
            node = _node_by_name(nodes, name)
            url = f"{node.base_url.rstrip('/')}/shares/{metadata.fragment_id}"
            try:
                r = client.delete(url, headers={"Authorization": f"Bearer {node.token}"})
                results[name] = r.status_code == 200
            except httpx.HTTPError:
                results[name] = False
    return results
