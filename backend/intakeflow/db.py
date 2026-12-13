from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker


def make_session_factory(url: str):
    kw = {'connect_args': {'check_same_thread': False}} if url.startswith('sqlite') else {}
    engine = create_engine(url, pool_pre_ping=True, **kw)
    if url.startswith('sqlite'):
        @event.listens_for(engine, 'connect')
        def set_sqlite_fk(dbapi_connection, connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute('PRAGMA foreign_keys=ON')
            cursor.close()
    return engine, sessionmaker(bind=engine, expire_on_commit=False, autoflush=False)
