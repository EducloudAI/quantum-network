"""Datatypes voor pharmacy.fragment."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FragmentNode:
    """Een fragnode-server met endpoint-info en shared bearer token."""

    name: str               # bv. "nbg" of "hel"
    base_url: str           # http://10.100.0.2:8000
    token: str              # FRAGNODE_TOKEN voor deze node


@dataclass(frozen=True)
class Share:
    """Eén share van een fragmenteerde payload."""

    node_name: str          # bij welke node deze share hoort
    share_index: int        # 0, 1, of 2
    ciphertext_part: bytes  # XOR-share van ciphertext
    key_part: bytes         # XOR-share van AEAD-key (32 bytes)


@dataclass(frozen=True)
class FragmentMetadata:
    """Metadata bewaard door master om recombine mogelijk te maken.

    Wordt opgeslagen in pharmacy-postgres, NIET op fragnodes.
    Zonder deze metadata kunnen fragnodes onderling de payload niet reconstrueren.
    """

    fragment_id: str        # UUID
    nonce: bytes            # 12-byte ChaCha20-Poly1305 nonce
    aad: bytes              # additional authenticated data (kan leeg zijn)
    plaintext_size: int     # voor sanity-check bij recombine
    ciphertext_size: int    # incl. 16-byte poly1305 tag
    node_names: tuple[str, ...]  # volgorde van shares: bv. ("fsn", "nbg", "hel")
