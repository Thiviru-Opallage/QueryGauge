from sqlalchemy import select
from sqlalchemy.orm import Session

from querygauge.models import Comment, Ticket
from querygauge.schemas import CommentResponse, TicketResponse

COMMENT_ORDER = (Comment.created_at.desc(), Comment.id.desc())


def list_tickets(session: Session, limit: int, offset: int) -> list[Ticket]:
    page = (
        select(Ticket)
        .order_by(Ticket.created_at.desc(), Ticket.id.desc())
        .limit(limit)
        .offset(offset)
    )
    return list(session.scalars(page))


def ticket_response(ticket: Ticket, comment: Comment | None) -> TicketResponse:
    return TicketResponse(
        id=ticket.id,
        subject=ticket.subject,
        created_at=ticket.created_at,
        latest_comment=CommentResponse.model_validate(comment) if comment else None,
    )


def fetch_baseline(session: Session, limit: int, offset: int) -> list[TicketResponse]:
    responses = []
    for ticket in list_tickets(session, limit, offset):
        latest = session.scalar(
            select(Comment)
            .where(Comment.ticket_id == ticket.id)
            .order_by(*COMMENT_ORDER)
            .limit(1)
        )
        responses.append(ticket_response(ticket, latest))
    return responses
