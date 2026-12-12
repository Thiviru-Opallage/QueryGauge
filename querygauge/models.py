from datetime import datetime

from sqlalchemy import ForeignKey, Index
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(primary_key=True)
    subject: Mapped[str]
    created_at: Mapped[datetime]


class Comment(Base):
    __tablename__ = "comments"

    id: Mapped[int] = mapped_column(primary_key=True)
    ticket_id: Mapped[int] = mapped_column(ForeignKey("tickets.id"))
    body: Mapped[str]
    created_at: Mapped[datetime]


Index("ix_tickets_page_order", Ticket.created_at.desc(), Ticket.id.desc())
Index(
    "ix_comments_latest",
    Comment.ticket_id,
    Comment.created_at.desc(),
    Comment.id.desc(),
)
