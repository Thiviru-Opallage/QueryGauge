from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CommentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_id: int
    body: str
    created_at: datetime


class TicketResponse(BaseModel):
    id: int
    subject: str
    created_at: datetime
    latest_comment: CommentResponse | None
