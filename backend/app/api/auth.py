"""V0 authentication — HTTP Basic with two fixed accounts.

This is intentionally minimal for V0; M-future will move to JWT and proper users.
"""

import secrets
from typing import Literal

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from app.config import settings

security = HTTPBasic()

Role = Literal["parent", "student"]


def authenticate(credentials: HTTPBasicCredentials = Depends(security)) -> Role:
    """Return the role of the authenticated user, or 401."""
    if secrets.compare_digest(credentials.username, settings.parent_username) and secrets.compare_digest(
        credentials.password, settings.parent_password
    ):
        return "parent"
    if secrets.compare_digest(credentials.username, settings.student_username) and secrets.compare_digest(
        credentials.password, settings.student_password
    ):
        return "student"
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid credentials",
        headers={"WWW-Authenticate": "Basic"},
    )


def require_parent(role: Role = Depends(authenticate)) -> Role:
    if role != "parent":
        raise HTTPException(status_code=403, detail="Parent role required")
    return role
