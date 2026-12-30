from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from cards.api.deps import SessionDep
from cards.api.errors import problem_response

router = APIRouter(tags=["health"])


@router.get("/health", response_model=None)
def health(request: Request, session: SessionDep) -> dict[str, str] | JSONResponse:
    try:
        session.execute(text("SELECT 1"))
    except SQLAlchemyError:
        return problem_response(
            status=503,
            code="database_unavailable",
            title="Database unavailable",
            detail="The database could not be reached.",
        )
    return {"status": "ok", "version": request.app.version, "database": "ok"}
