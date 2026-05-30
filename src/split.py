"""
Split-functie: plaintext → 3 shares + metadata.

Fase 1 algoritme (3-of-3 XOR):
    1. Genereer 32-byte AEAD-key K en 12-byte nonce N.
    2. Versleutel plaintext met ChaCha20-Poly1305 → ciphertext C (incl. tag).
    3. Genereer 2 random byte-strings R1, R2 van lengte len(C).
    4. Splits ciphertext: S1 = R1, S2 = R2, S3 = C XOR R1 XOR R2.
    5. Genereer 2 random 32-byte strings K1, K2.
    6. Splits key: KS1 = K1, KS2 = K2, KS3 = K XOR K1 XOR K2.
    7. Vernietig K, R1, R2, K1, K2 (niet bewaren).

Mutual information per share = 0 (information-theoretic security):
    - S1 = R1 (puur random) — geen info over C
    - KS1 = K1 (puur random) — geen info over K
    - Idem voor S2/KS2 en alle 1-of-1 / 2-of-3 subsets

Recombine vereist alle 3 shares: S1 XOR S2 XOR S3 = C, KS1 XOR KS2 XOR KS3 = K.
"""
from __future__ import annotations

import os
import secrets
import uuid

from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305

from .types import FragmentMetadata, Share

KEY_BYTES = 32          # ChaCha20-Poly1305 key
NONCE_BYTES = 12        # ChaCha20-Poly1305 nonce


def _xor_bytes(*chunks: bytes) -> bytes:
    if not chunks:
        return b""
    n = len(chunks[0])
    for c in chunks:
        if len(c) != n:
            raise ValueError("XOR chunks must be equal length")
    out = bytearray(n)
    for c in chunks:
        for i, b in enumerate(c):
            out[i] ^= b
    return bytes(out)


def split(
    plaintext: bytes,
    node_names: tuple[str, str, str],
    aad: bytes = b"",
    fragment_id: str | None = None,
) -> tuple[FragmentMetadata, list[Share]]:
    """Split a plaintext into 3 shares for distribution to fragnodes.

    Args:
        plaintext: bytes to fragment
        node_names: 3 node identifiers (volgorde matters voor recombine!)
        aad: additional authenticated data (cleartext but integrity-protected)
        fragment_id: UUID; nieuwe wordt gegenereerd als None

    Returns:
        (metadata, [share_0, share_1, share_2])
    """
    if not isinstance(plaintext, (bytes, bytearray)):
        raise TypeError("plaintext must be bytes")
    if len(node_names) != 3:
        raise ValueError("exactly 3 node_names required (3-of-3 scheme)")
    if not plaintext:
        raise ValueError("plaintext cannot be empty")

    # 1-2. AEAD encrypt
    key = ChaCha20Poly1305.generate_key()
    nonce = os.urandom(NONCE_BYTES)
    aead = ChaCha20Poly1305(key)
    ciphertext = aead.encrypt(nonce, bytes(plaintext), aad)

    # 3-4. Split ciphertext via XOR (random R1, R2; S3 = C^R1^R2)
    r1 = secrets.token_bytes(len(ciphertext))
    r2 = secrets.token_bytes(len(ciphertext))
    s1 = r1
    s2 = r2
    s3 = _xor_bytes(ciphertext, r1, r2)

    # 5-6. Split key via XOR (random K1, K2; KS3 = K^K1^K2)
    k1 = secrets.token_bytes(KEY_BYTES)
    k2 = secrets.token_bytes(KEY_BYTES)
    ks1 = k1
    ks2 = k2
    ks3 = _xor_bytes(key, k1, k2)

    fid = fragment_id or str(uuid.uuid4())

    metadata = FragmentMetadata(
        fragment_id=fid,
        nonce=nonce,
        aad=aad,
        plaintext_size=len(plaintext),
        ciphertext_size=len(ciphertext),
        node_names=tuple(node_names),
    )

    shares = [
        Share(node_name=node_names[0], share_index=0, ciphertext_part=s1, key_part=ks1),
        Share(node_name=node_names[1], share_index=1, ciphertext_part=s2, key_part=ks2),
        Share(node_name=node_names[2], share_index=2, ciphertext_part=s3, key_part=ks3),
    ]

    # 7. Best-effort vernietigen van intermediaten (Python heeft geen secure-erase)
    del key, r1, r2, k1, k2

    return metadata, shares
