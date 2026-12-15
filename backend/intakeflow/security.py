"""M10 security helpers: shared rate limiting, security headers, safe errors, audit logging."""
from __future__ import annotations

import hashlib
import hmac
import logging
import uuid
from datetime import timedelta

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy import delete, func, select

from .models import RateLimitEvent, utc_now

audit = logging.getLogger('intakeflow.audit')
errors = logging.getLogger('intakeflow.errors')

# bucket -> (max events, window seconds)
LIMITS = {
    'login_user': (10, 15 * 60),      # failed sign-ins per account identifier
    'login_ip': (40, 15 * 60),        # failed sign-ins per client address
    'register_ip': (8, 5 * 60),       # registration attempts per client address
    'enquiry_ip': (6, 60 * 60),       # public enquiries per client address
    'assistant_ip': (30, 60 * 60),    # public assistant questions per client address
    'enquiry_email': (3, 24 * 60 * 60),  # public enquiries per email address
}

CSP = ("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
       "font-src 'self'; connect-src 'self'; frame-src 'self'; frame-ancestors 'self'; form-action 'self'; "
       "base-uri 'self'; object-src 'none'")


def client_ip(request: Request) -> str:
    # Behind a reverse proxy, run uvicorn with --proxy-headers and --forwarded-allow-ips so this is the real client.
    return request.client.host if request.client else 'unknown'


class RateLimiter:
    def __init__(self, secret: str):
        self._key = hashlib.sha256(('rate-limit:' + secret).encode()).digest()

    def _hash(self, value: str) -> str:
        return hmac.new(self._key, value.strip().lower().encode(), hashlib.sha256).hexdigest()

    def _count(self, session, bucket: str, value: str) -> int:
        limit, window = LIMITS[bucket]
        since = utc_now() - timedelta(seconds=window)
        return session.scalar(select(func.count(RateLimitEvent.id)).where(
            RateLimitEvent.bucket == bucket, RateLimitEvent.key_hash == self._hash(value),
            RateLimitEvent.created_at >= since)) or 0

    def blocked(self, session, bucket: str, value: str) -> bool:
        return self._count(session, bucket, value) >= LIMITS[bucket][0]

    def check(self, session, bucket: str, value: str, message: str = 'Too many attempts. Try again later'):
        if self.blocked(session, bucket, value):
            audit.warning('rate_limited bucket=%s', bucket)
            raise HTTPException(429, message)

    def hit(self, session, bucket: str, value: str, commit: bool = True):
        session.add(RateLimitEvent(bucket=bucket, key_hash=self._hash(value), created_at=utc_now()))
        if commit:
            session.commit()

    def consume(self, session, bucket: str, value: str, message: str = 'Too many attempts. Try again later'):
        """Check then record one event (for actions limited regardless of success)."""
        self.check(session, bucket, value, message)
        self.hit(session, bucket, value)

    def clear(self, session, bucket: str, value: str):
        session.execute(delete(RateLimitEvent).where(RateLimitEvent.bucket == bucket,
                                                     RateLimitEvent.key_hash == self._hash(value)))
        session.commit()

    @staticmethod
    def purge_expired(session, older_than_seconds: int = 2 * 24 * 60 * 60) -> int:
        result = session.execute(delete(RateLimitEvent).where(
            RateLimitEvent.created_at < utc_now() - timedelta(seconds=older_than_seconds)))
        session.commit()
        return result.rowcount or 0


def install_security_middleware(app, settings):
    @app.middleware('http')
    async def security_headers(request: Request, call_next):
        request.state.request_id = uuid.uuid4().hex[:12]
        response = await call_next(request)
        path = request.url.path
        if path.startswith('/api/') or path in ('/student', '/staff', '/login', '/register') or path.startswith('/staff/'):
            response.headers['Cache-Control'] = 'no-store'
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['Referrer-Policy'] = 'no-referrer'
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'
        response.headers['Content-Security-Policy'] = CSP
        response.headers['Permissions-Policy'] = 'camera=(), microphone=(), geolocation=(), payment=()'
        response.headers['Cross-Origin-Opener-Policy'] = 'same-origin'
        response.headers['X-Request-ID'] = request.state.request_id
        if settings.cookie_secure:
            response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        return response

    @app.exception_handler(Exception)
    async def unhandled(request: Request, exc: Exception):
        rid = getattr(request.state, 'request_id', '-')
        errors.exception('unhandled error request_id=%s path=%s', rid, request.url.path)
        return JSONResponse({'detail': 'Internal server error', 'request_id': rid}, status_code=500)


def configure_logging():
    root = logging.getLogger('intakeflow')
    if not root.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter('%(asctime)s %(levelname)s %(name)s %(message)s'))
        root.addHandler(handler)
        root.setLevel(logging.INFO)
