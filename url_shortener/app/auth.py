import os
import base64
import hashlib
import hmac
import json
import time

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

ALGORITHM = "HS256"
bearer_scheme = HTTPBearer(auto_error=False)


def _base64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def _decode_and_verify(token: str, secret_key: str) -> dict:
    parts = token.split(".")
    if len(parts) != 3:
        raise ValueError("invalid token format")

    header_b64, payload_b64, signature_b64 = parts
    try:
        header = json.loads(_base64url_decode(header_b64).decode("utf-8"))
        payload = json.loads(_base64url_decode(payload_b64).decode("utf-8"))
        provided_signature = _base64url_decode(signature_b64)
    except (ValueError, json.JSONDecodeError) as exc:
        raise ValueError("invalid token encoding") from exc

    if header.get("alg") != ALGORITHM or header.get("typ") != "JWT":
        raise ValueError("invalid token header")

    signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
    expected_signature = hmac.new(
        secret_key.encode("utf-8"),
        signing_input,
        hashlib.sha256,
    ).digest()

    if not hmac.compare_digest(provided_signature, expected_signature):
        raise ValueError("invalid token signature")

    exp = payload.get("exp")
    if not isinstance(exp, int) or exp <= int(time.time()):
        raise ValueError("token expired")

    return payload


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> str:
    """Extract and validate JWT token from Authorization header."""
    if not credentials or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=403, detail="forbidden")

    secret_key = os.getenv("SECRET_KEY")
    if not secret_key:
        raise HTTPException(status_code=500, detail="server misconfigured")

    token = credentials.credentials
    try:
        payload = _decode_and_verify(token, secret_key)
    except ValueError as exc:
        raise HTTPException(status_code=403, detail="forbidden") from exc

    subject = payload.get("sub")
    if not subject:
        raise HTTPException(status_code=403, detail="forbidden")

    return subject
