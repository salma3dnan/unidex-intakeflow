from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker


def normalize_database_url(url: str) -> str:
    """Use the installed psycopg 3 driver for plain PostgreSQL URLs.

    Hosting providers such as Render hand out ``postgres://`` or ``postgresql://``
    connection strings, which SQLAlchemy would map to the psycopg2 driver (not installed).
    """
    url = (url or '').strip()
    # tolerate a pasted "psql 'postgresql://...'" snippet or surrounding quotes (common when copying from a console)
    if url.startswith('psql '):
        url = url[5:].strip()
    if len(url) > 1 and url[0] == url[-1] and url[0] in ('"', "'"):
        url = url[1:-1].strip()
    for prefix in ('postgres://', 'postgresql://'):
        if url.startswith(prefix):
            return 'postgresql+psycopg://' + url[len(prefix):]
    return url


def make_session_factory(url: str):
    url = normalize_database_url(url)
    kw = {'connect_args': {'check_same_thread': False}} if url.startswith('sqlite') else {}
    engine = create_engine(url, pool_pre_ping=True, **kw)
    if url.startswith('sqlite'):
        @event.listens_for(engine, 'connect')
        def set_sqlite_fk(dbapi_connection, connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute('PRAGMA foreign_keys=ON')
            cursor.close()
    return engine, sessionmaker(bind=engine, expire_on_commit=False, autoflush=False)


def describe_database_url(raw: str | None) -> str:
    """Shape of a connection string for error messages, without revealing credentials or host."""
    raw = raw or ''
    scheme = raw.split('://', 1)[0][:20] if '://' in raw else '(no scheme)'
    return (f'length={len(raw)} scheme={scheme!r} has_at={"@" in raw} spaces={" " in raw.strip()} '
            f'quotes={any(q in raw for q in "\"\'")} newline={"\n" in raw} starts_with_psql={raw.strip().startswith("psql")}')
