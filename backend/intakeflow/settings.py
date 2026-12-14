"""Runtime configuration with fail-closed production rules (M10).

Environment variables are the only source of secrets. Nothing secret has a default.
`APP_ENV` selects the profile:

* ``development`` (default) - local work; demo data only when ``DEMO_MODE=true``.
* ``test``                 - automated tests.
* ``production``           - refuses to start unless every safety requirement holds.
"""
from __future__ import annotations

import logging
import os
import secrets
from dataclasses import dataclass, field

log = logging.getLogger('intakeflow.settings')

TRUE = {'1', 'true', 'yes', 'on'}


def _flag(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None or value.strip() == '':
        return default
    return value.strip().lower() in TRUE


class ConfigurationError(RuntimeError):
    """Raised when the configuration is unsafe for the selected environment."""


@dataclass(frozen=True)
class Settings:
    env: str
    database_url: str
    demo_mode: bool
    session_secret: str
    session_secret_ephemeral: bool
    cookie_secure: bool
    allowed_hosts: tuple[str, ...]
    demo_registration_enabled: bool
    demo_invitation_code: str | None
    invitation_registration_enabled: bool
    public_base_url: str | None
    staging_notice: bool = False
    problems: tuple[str, ...] = field(default_factory=tuple)

    @property
    def is_production(self) -> bool:
        return self.env == 'production'


def load_settings(database_url: str, seed_demo: bool | None = None) -> Settings:
    env = (os.getenv('APP_ENV') or 'development').strip().lower()
    if env not in {'development', 'test', 'production'}:
        raise ConfigurationError(f'APP_ENV must be development, test or production (got {env!r})')

    demo_mode = _flag('DEMO_MODE', False) if seed_demo is None else bool(seed_demo)

    raw_secret = os.getenv('SESSION_SECRET') or ''
    ephemeral = not raw_secret
    secret = raw_secret or secrets.token_urlsafe(48)

    cookie_secure = _flag('COOKIE_SECURE', env == 'production')
    # ALLOWED_HOSTS wins; on Render the platform-set service hostname is the fallback.
    raw_hosts = os.getenv('ALLOWED_HOSTS') or os.getenv('RENDER_EXTERNAL_HOSTNAME') or ''
    hosts = tuple(h.strip() for h in raw_hosts.split(',') if h.strip())

    demo_code = (os.getenv('DEMO_INVITATION_CODE') or '').strip() or None
    demo_registration = demo_mode and _flag('ENABLE_DEMO_REGISTRATION', True) and demo_code is not None
    invitation_registration = _flag('ENABLE_INVITATION_REGISTRATION', True)

    problems: list[str] = []
    if env == 'production':
        if ephemeral or len(raw_secret) < 32:
            problems.append('SESSION_SECRET must be set to at least 32 random characters')
        if raw_secret.lower().startswith('replace'):
            problems.append('SESSION_SECRET still contains the .env.example placeholder')
        if demo_mode:
            problems.append('DEMO_MODE must be false: demo accounts and synthetic data are not allowed in production')
        if _flag('ENABLE_DEMO_REGISTRATION', False) or demo_code:
            problems.append('Shared demo invitation codes are not allowed in production; unset DEMO_INVITATION_CODE')
        if not cookie_secure:
            problems.append('COOKIE_SECURE must be true in production (HTTPS only)')
        if not hosts:
            problems.append('ALLOWED_HOSTS must list the public host name(s)')
        if database_url.startswith('sqlite'):
            problems.append('Production must use PostgreSQL; SQLite is for local demonstration only')
        if problems:
            raise ConfigurationError('Unsafe production configuration:\n - ' + '\n - '.join(problems))
    elif ephemeral:
        log.warning('SESSION_SECRET missing: an ephemeral development-only signing key is in use; sessions end on restart')

    return Settings(env=env, database_url=database_url, demo_mode=demo_mode, session_secret=secret,
                    session_secret_ephemeral=ephemeral, cookie_secure=cookie_secure, allowed_hosts=hosts,
                    demo_registration_enabled=demo_registration, demo_invitation_code=demo_code if demo_mode else None,
                    invitation_registration_enabled=invitation_registration,
                    staging_notice=_flag('STAGING_NOTICE', False),
                    public_base_url=(os.getenv('PUBLIC_BASE_URL') or os.getenv('RENDER_EXTERNAL_URL') or '').rstrip('/') or None,
                    problems=tuple(problems))
