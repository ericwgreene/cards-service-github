from sqlalchemy import select
from sqlalchemy.orm import Session

from cards.models import Authorization


def list_for_card(
    session: Session, card_id: str, *, approved: bool | None = None
) -> list[Authorization]:
    query = (
        select(Authorization)
        .where(Authorization.card_id == card_id)
        .order_by(Authorization.created_at, Authorization.id)
    )
    if approved is not None:
        query = query.where(Authorization.approved == approved)
    return list(session.scalars(query))
