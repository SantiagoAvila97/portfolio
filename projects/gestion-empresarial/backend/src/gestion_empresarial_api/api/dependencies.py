from collections.abc import Iterator

from fastapi import HTTPException, Request, status
from sqlalchemy.orm import Session, sessionmaker

DATABASE_UNAVAILABLE = "La base de datos no está disponible."


def get_session(request: Request) -> Iterator[Session]:
    session_factory: sessionmaker[Session] | None = getattr(
        request.app.state, "session_factory", None
    )
    if session_factory is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=DATABASE_UNAVAILABLE,
        )

    with session_factory() as session:
        yield session
