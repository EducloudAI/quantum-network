"""Datatypes for pharmacy.fragment."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FragmentNode:
    """A fragnode server with endpoint info and shared bearer token."""

    name: str               # e.g. "nbg" or "hel"
    base_url: str           # http://10.100.0.2:8000
    token: str              # FRAGNODE_TOKEN for this node


@dataclass(frozen=True)
class Share:
    """One share of a fragmented payload."""

    node_name: str          # which node this share belongs to
    share_index: int        # 0, 1, or 2
    ciphertext_part: bytes  # XOR share of the ciphertext
    key_part: bytes         # XOR share of the AEAD key (32 bytes)


@dataclass(frozen=True)
class FragmentMetadata:
    """Metadata retained by the master to enable recombination.

    Stored in pharmacy-postgres, NOT on the fragnodes.
    Without this metadata, the fragnodes cannot together reconstruct the payload.
    """

    fragment_id: str        # UUID
    nonce: bytes            # 12-byte ChaCha20-Poly1305 nonce
    aad: bytes              # additional authenticated data (may be empty)
    plaintext_size: int     # for sanity-check during recombination
    ciphertext_size: int    # incl. 16-byte poly1305 tag
    node_names: tuple[str, ...]  # order of shares: e.g. ("fsn", "nbg", "hel")
