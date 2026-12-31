from sqlalchemy import select
from sqlalchemy.orm import Session

from cards.models import Card


def get(session: Session, card_id: str) -> Card | None:
    return session.get(Card, card_id)


def list_all(session: Session, *, status: str | None = None) -> list[Card]:
    query = select(Card).order_by(Card.id)
    if status is not None:
        query = query.where(Card.status == status)
    return list(session.scalars(query))
