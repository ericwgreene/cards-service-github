from fastapi import APIRouter, Request
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from cards.api.deps import SessionDep
from cards.domain.errors import DatabaseUnavailable

router = APIRouter(tags=["health"])


@router.get("/health", response_model=None)
def health(request: Request, session: SessionDep) -> dict[str, str]:
    try:
        session.execute(text("SELECT 1"))
    except SQLAlchemyError:
        raise DatabaseUnavailable("The database could not be reached.") from None
    return {"status": "ok", "version": request.app.version, "database": "ok"}
