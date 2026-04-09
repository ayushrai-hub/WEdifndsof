from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Literal, Optional

import jwt
from werkzeug.security import check_password_hash, generate_password_hash


Role = Literal["student", "company"]


def hash_password(password: str) -> str:
    return generate_password_hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    return check_password_hash(password_hash, password)


@dataclass(frozen=True)
class TokenClaims:
    sub: str
    role: Optional[str]


def issue_token(*, subject: str, role: Optional[str], secret: str, issuer: str, ttl_seconds: int) -> str:
    now = int(time.time())
    payload = {
        "iss": issuer,
        "iat": now,
        "exp": now + ttl_seconds,
        "sub": subject,
    }
    if role:
        payload["role"] = role
    return jwt.encode(payload, secret, algorithm="HS256")


def decode_token(token: str, *, secret: str, issuer: str) -> TokenClaims:
    payload = jwt.decode(token, secret, algorithms=["HS256"], issuer=issuer)
    return TokenClaims(sub=str(payload["sub"]), role=payload.get("role"))

