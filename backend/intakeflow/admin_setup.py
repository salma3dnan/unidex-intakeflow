"""One-time first-administrator setup for hosts without a shell (M11 staging on Render Free).

Enabled only when ADMIN_SETUP_TOKEN is set (Render generates it; the owner reads it in the dashboard) AND no
administrator exists. The token is compared in constant time, attempts are rate-limited and audited, and the endpoint
is permanently inert once an administrator exists. Remove ADMIN_SETUP_TOKEN after use."""
from __future__ import annotations

import hmac
import os
import re

from argon2 import PasswordHasher
from fastapi import Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select

from . import audit_log
from .models import Stage, Staff
from .seed import STAGE_NAMES
from .security import client_ip


class SetupIn(BaseModel):
    model_config = ConfigDict(extra='forbid')
    token: str = Field(min_length=20, max_length=200)
    username: str = Field(min_length=3, max_length=60, pattern=r'^[a-z0-9._-]+$')
    display_name: str = Field(min_length=2, max_length=100)
    password: str = Field(min_length=14, max_length=200)


def strong(pw: str) -> bool:
    return len(pw) >= 14 and all(re.search(p, pw) for p in (r'[a-z]', r'[A-Z]', r'[0-9]'))


def register(app, get_session, limiter):
    def available(session) -> bool:
        return bool(os.getenv('ADMIN_SETUP_TOKEN')) and session.scalar(select(Staff.id).where(Staff.role == 'admin').limit(1)) is None

    @app.get('/api/setup/status')
    def setup_status(session=Depends(get_session)):
        return {'available': available(session)}

    @app.post('/api/setup/admin', status_code=201)
    def setup_admin(body: SetupIn, request: Request, session=Depends(get_session)):
        limiter.consume(session, 'login_ip', client_ip(request), 'Too many attempts. Try again later')
        if not available(session):
            raise HTTPException(404, 'Not available')
        if not hmac.compare_digest(body.token.encode(), os.environ['ADMIN_SETUP_TOKEN'].encode()):
            audit_log.record(session, 'public', None, 'admin_setup', outcome='denied')
            raise HTTPException(403, 'Invalid setup token')
        if not strong(body.password):
            raise HTTPException(400, 'Password must have 14+ characters with upper- and lowercase letters and a digit')
        if session.scalar(select(Stage.id).limit(1)) is None:
            session.add_all([Stage(name=n, sequence=i) for i, n in enumerate(STAGE_NAMES)])
        if session.scalar(select(Staff.id).where(Staff.username == body.username)):
            raise HTTPException(409, 'Username already exists')
        admin = Staff(username=body.username, display_name=body.display_name.strip(), role='admin', password_hash=PasswordHasher().hash(body.password))
        session.add(admin); session.flush()
        audit_log.record(session, 'system', admin.id, 'admin_setup_completed', 'staff', str(admin.id), commit=False)
        session.commit()
        return {'created': True, 'username': admin.username}
