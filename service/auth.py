"""REST bearer/JWT protection and safe loopback-only unauthenticated mode."""

from __future__ import annotations

import hmac
import ipaddress
import os
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

_bearer = HTTPBearer(auto_error=False, description="FofaMap service token or signed JWT")


def _loopback(value: str) -> bool:
    try:
        return ipaddress.ip_address(value).is_loopback
    except ValueError:
        return value == "localhost"


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(status_code=401, detail=detail, headers={"WWW-Authenticate": "Bearer"})


async def require_service_auth(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> None:
    service_token = os.getenv("FOFAMAP_SERVICE_TOKEN", "")
    public_key = os.getenv("FOFAMAP_JWT_PUBLIC_KEY", "")
    issuer = os.getenv("FOFAMAP_JWT_ISSUER", "")
    configured_audience = os.getenv("FOFAMAP_JWT_AUDIENCE")
    audience = "fofamap" if configured_audience is None else configured_audience
    jwt_enabled = bool(public_key.strip() and issuer.strip() and audience.strip())
    if not service_token and not jwt_enabled:
        if public_key or issuer or configured_audience:
            raise HTTPException(status_code=503, detail="incomplete JWT configuration")
        if not _loopback(os.getenv("FOFAMAP_BIND_HOST", "127.0.0.1")):
            raise HTTPException(status_code=503, detail="unauthenticated service may bind only to loopback")
        peer = request.client
        if not peer or (peer.host != "testclient" and not _loopback(peer.host)):
            raise HTTPException(status_code=403, detail="unauthenticated access requires a loopback client")
        return
    token = credentials.credentials.strip() if credentials else ""
    if not token or len(request.headers.getlist("authorization")) != 1:
        raise _unauthorized("Bearer token required")
    if service_token and hmac.compare_digest(token.encode(), service_token.encode()):
        return
    if jwt_enabled:
        try:
            jwt.decode(token, public_key, algorithms=["RS256", "ES256"], issuer=issuer, audience=audience, options={"require": ["exp"]})
            return
        except (jwt.PyJWTError, ValueError, TypeError):
            raise _unauthorized("invalid JWT") from None
    raise _unauthorized("invalid bearer token")
