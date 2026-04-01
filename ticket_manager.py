"""
FreshService-style ticket queue manager for AutogenAI IT Support.
Handles ticket triage, SLA monitoring, and escalation.
"""
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Optional
import uuid


PRIORITY_SLA_HOURS = {
    "P1": 1,
    "P2": 4,
    "P3": 8,
    "P4": 24,
}

ESCALATION_QUEUE = []


@dataclass
class Ticket:
    title: str
    category: str
    priority: str
    assignee: Optional[str] = None
    status: str = "open"
    created_at: datetime = field(default_factory=datetime.utcnow)
    ticket_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8].upper())
    notes: List[str] = field(default_factory=list)

    @property
    def sla_deadline(self) -> datetime:
        hours = PRIORITY_SLA_HOURS.get(self.priority, 24)
        return self.created_at + timedelta(hours=hours)

    @property
    def is_breached(self) -> bool:
        return datetime.utcnow() > self.sla_deadline and self.status != "resolved"

    def add_note(self, note: str) -> None:
        self.notes.append(f"[{datetime.utcnow().strftime('%H:%M')}] {note}")

    def resolve(self) -> None:
        self.status = "resolved"
        self.add_note("Ticket resolved.")

    def to_dict(self) -> dict:
        return {
            "id": self.ticket_id,
            "title": self.title,
            "category": self.category,
            "priority": self.priority,
            "assignee": self.assignee,
            "status": self.status,
            "sla_deadline": self.sla_deadline.isoformat(),
            "breached": self.is_breached,
        }


class TicketQueue:
    def __init__(self):
        self._tickets: List[Ticket] = []

    def create_ticket(self, title: str, category: str, priority: str,
                      assignee: Optional[str] = None) -> Ticket:
        ticket = Ticket(title=title, category=category, priority=priority, assignee=assignee)
        self._tickets.append(ticket)
        if priority == "P1":
            ESCALATION_QUEUE.append(ticket.ticket_id)
        return ticket

    def get_open_tickets(self) -> List[Ticket]:
        return [t for t in self._tickets if t.status == "open"]

    def get_breached_tickets(self) -> List[Ticket]:
        return [t for t in self._tickets if t.is_breached]

    def get_by_priority(self, priority: str) -> List[Ticket]:
        return [t for t in self._tickets if t.priority == priority and t.status == "open"]

    def summary(self) -> dict:
        open_t = self.get_open_tickets()
        breached = self.get_breached_tickets()
        return {
            "total": len(self._tickets),
            "open": len(open_t),
            "breached": len(breached),
            "by_priority": {p: len(self.get_by_priority(p)) for p in PRIORITY_SLA_HOURS},
        }
