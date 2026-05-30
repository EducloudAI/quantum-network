"""
Recombine-functie: 3 shares + metadata → plaintext.

Reverse van split.py:
    1. XOR alle 3 ciphertext-shares → ciphertext C
    2. XOR alle 3 key-shares → AEAD-key K
    3. AEAD-decrypt(C, K, nonce, aad) → plaintext
"""
from __future__ import annotations

from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305

from .split import _xor_bytes
from .types import FragmentMetadata, Share


def recombine(metadata: FragmentMetadata, shares: list[Share]) -> bytes:
    """Recombine 3 shares back to the original plaintext.

    Args:
        metadata: FragmentMetadata as returned by split() — bevat nonce, aad, sizes
        shares: list van 3 Share objects, willekeurige volgorde

    Returns:
        Original plaintext bytes.

    Raises:
        ValueError: bij verkeerd aantal shares, ontbrekende index, of size-mismatch
        cryptography.exceptions.InvalidTag: bij integrity-failure (aad of ciphertext gewijzigd)
    """
    if len(shares) != 3:
        raise ValueError(f"need exactly 3 shares, got {len(shares)}")

    # Sort shares by share_index for deterministic order
    shares_sorted = sorted(shares, key=lambda s: s.share_index)
    if [s.share_index for s in shares_sorted] != [0, 1, 2]:
        raise ValueError("shares must have indices 0, 1, 2 — possibly duplicate or missing")

    # Reconstruct ciphertext en key via XOR
    ciphertext = _xor_bytes(*[s.ciphertext_part for s in shares_sorted])
    key = _xor_bytes(*[s.key_part for s in shares_sorted])

    if len(ciphertext) != metadata.ciphertext_size:
        raise ValueError(
            f"reconstructed ciphertext size mismatch: "
            f"expected {metadata.ciphertext_size}, got {len(ciphertext)}"
        )

    aead = ChaCha20Poly1305(key)
    plaintext = aead.decrypt(metadata.nonce, ciphertext, metadata.aad)

    if len(plaintext) != metadata.plaintext_size:
        raise ValueError(
            f"plaintext size mismatch: expected {metadata.plaintext_size}, got {len(plaintext)}"
        )

    return plaintext
