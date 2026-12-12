from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from querygauge.models import Comment, Ticket

START = datetime(2025, 3, 8, 9)
SUBJECTS = (
    "Password reset link expired",
    "Missing export in activity report",
    "Email notifications delayed",
    "Unable to open billing settings",
    "Requesting a workspace invite",
    "Invoice download returns an error",
    "Two-factor authentication prompt repeats",
    "Team member cannot access shared folder",
    "Update the billing contact",
    "Clarify attachment size limits",
    "Request access to archived reports",
    "Mobile sign-in loops back to login",
)
UPDATES = (
    "Sent a fresh reset link and asked the customer to confirm.",
    "The export has been regenerated and is ready to download.",
    "We traced the delay to a backlog and replayed the notifications.",
    "Billing settings are available again. Please refresh the page.",
    "The workspace invitation has been resent.",
    "We have reproduced the issue and are reviewing the logs.",
)


def seed_demo(session: Session) -> None:
    """Populate an empty database with the benchmark fixture."""
    if session.scalar(select(Ticket.id).limit(1)) is not None:
        return

    tickets = [
        Ticket(
            id=ticket_id,
            subject=SUBJECTS[(55 - ticket_id) % len(SUBJECTS)],
            created_at=START + timedelta(minutes=(ticket_id - 1) // 2),
        )
        for ticket_id in range(1, 56)
    ]
    session.add_all(tickets)
    session.flush()
    session.add_all(
        Comment(
            id=ticket.id * 10,
            ticket_id=ticket.id,
            created_at=ticket.created_at + timedelta(minutes=1),
            body=UPDATES[(55 - ticket.id) % len(UPDATES)],
        )
        for ticket in tickets
        if ticket.id not in (4, 53) and ticket.id % 7 != 0
    )
    session.add_all(
        [
            Comment(id=551, ticket_id=55, created_at=START + timedelta(minutes=28),
                    body="Confirmed the new link works. Closing this ticket."),
            Comment(id=552, ticket_id=55, created_at=START + timedelta(minutes=27),
                    body="Customer reported the original link had expired."),
            Comment(id=541, ticket_id=54, created_at=START + timedelta(minutes=27),
                    body="Customer confirmed the regenerated export includes all rows."),
            Comment(id=51, ticket_id=5, created_at=START + timedelta(minutes=3),
                    body="Support verified the archived report is available."),
            Comment(id=52, ticket_id=5, created_at=START + timedelta(minutes=2),
                    body="Investigating the archive request."),
        ]
    )
    session.commit()
