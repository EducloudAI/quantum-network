"""
fragnode FastAPI service.

Endpoints:
    GET  /health                   - liveness check
    GET  /stats                    - share count and byte total
    POST /shares/{fragment_id}     - store (binary body)
    GET  /shares/{fragment_id}     - retrieve
    DELETE /shares/{fragment_id}   - delete
    GET  /metrics                  - Prometheus exposition (later, ADR-005)

Authentication: Bearer token in `Authorization: Bearer <token>`. The token
is read from the FRAGNODE_TOKEN environment variable. The master knows the
token; the fragnode verifies it.

Listen-bind: defaults to 10.100.0.0:8000 (WireGuard interface). Not public.
"""
from __future__ import annotations

import hashlib
import os
import secrets

from fastapi import Depends, FastAPI, HTTPException, Request, Response, status
from fastapi.responses import JSONResponse

from .storage import ShareStorage


def _hash_token(t: str) -> str:
    return hashlib.sha256(t.encode("utf-8")).hexdigest()[:16]


def _get_token() -> str:
    token = os.environ.get("FRAGNODE_TOKEN")
    if not token or len(token) < 32:
        raise RuntimeError(
            "FRAGNODE_TOKEN environment variable must be set with a strong (>=32 char) shared secret"
        )
    return token


def _get_db_path() -> str:
    return os.environ.get("FRAGNODE_DB_PATH", "/var/lib/fragnode/shares.db")


# -- App factory ------------------------------------------------------------
def create_app() -> FastAPI:
    app = FastAPI(
        title="fragnode",
        description="Fragment share-storage service for AI-Native pharmacy quantum-testbed (ADR-007)",
        version="0.1.0",
    )

    expected_token = _get_token()
    storage = ShareStorage(_get_db_path())

    async def auth(request: Request) -> str:
        auth_header = request.headers.get("authorization", "")
        if not auth_header.startswith("Bearer "):
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "missing bearer token")
        provided = auth_header[len("Bearer ") :].strip()
        # Constant-time compare to prevent timing attacks
        if not secrets.compare_digest(provided, expected_token):
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid token")
        return _hash_token(provided)

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok", "service": "fragnode", "version": "0.1.0"}

    @app.get("/stats")
    def stats(actor: str = Depends(auth)) -> dict:
        return storage.stats()

    @app.post("/shares/{fragment_id}")
    async def store_share(
        fragment_id: str,
        request: Request,
        actor: str = Depends(auth),
    ) -> JSONResponse:
        if not fragment_id or len(fragment_id) > 128:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "invalid fragment_id")
        body = await request.body()
        if not body:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "empty body")
        if len(body) > 10 * 1024 * 1024:
            raise HTTPException(status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, "share too large (max 10 MB)")
        result = storage.store(fragment_id, body, actor=actor)
        return JSONResponse(result, status_code=status.HTTP_201_CREATED)

    @app.get("/shares/{fragment_id}")
    def retrieve_share(
        fragment_id: str,
        actor: str = Depends(auth),
    ) -> Response:
        result = storage.retrieve(fragment_id, actor=actor)
        if result is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "share not found")
        return Response(
            content=result["share_data"],
            media_type="application/octet-stream",
            headers={
                "X-Integrity-Hash": result["integrity_hash"],
                "X-Stored-At": result["stored_at"],
                "X-Size-Bytes": str(result["size_bytes"]),
            },
        )

    @app.delete("/shares/{fragment_id}")
    def delete_share(
        fragment_id: str,
        actor: str = Depends(auth),
    ) -> dict:
        ok = storage.delete(fragment_id, actor=actor)
        if not ok:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "share not found")
        return {"deleted": fragment_id}

    return app


# -- ASGI entrypoint --------------------------------------------------------
app = create_app()


if __name__ == "__main__":
    import uvicorn

    host = os.environ.get("FRAGNODE_HOST", "127.0.0.1")
    port = int(os.environ.get("FRAGNODE_PORT", "8000"))
    uvicorn.run(app, host=host, port=port)
