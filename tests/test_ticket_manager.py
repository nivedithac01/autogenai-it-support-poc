import pytest
from ticket_manager import Ticket, TicketQueue, PRIORITY_SLA_HOURS


def test_ticket_creation():
    t = Ticket(title="Laptop won't boot", category="Hardware", priority="P2")
    assert t.status == "open"
    assert t.priority == "P2"
    assert len(t.ticket_id) == 8


def test_ticket_sla_deadline():
    from datetime import timedelta
    t = Ticket(title="Test", category="Software", priority="P1")
    expected = t.created_at + timedelta(hours=1)
    assert abs((t.sla_deadline - expected).total_seconds()) < 2


def test_ticket_resolve():
    t = Ticket(title="VPN issue", category="Network", priority="P3")
    t.resolve()
    assert t.status == "resolved"


def test_queue_create_and_summary():
    q = TicketQueue()
    q.create_ticket("macOS login", "Software", "P2", "alice")
    q.create_ticket("Printer offline", "Hardware", "P3")
    summary = q.summary()
    assert summary["open"] == 2
    assert summary["total"] == 2


def test_queue_p1_escalation():
    import ticket_manager
    ticket_manager.ESCALATION_QUEUE.clear()
    q = TicketQueue()
    t = q.create_ticket("Server down", "Infrastructure", "P1")
    assert t.ticket_id in ticket_manager.ESCALATION_QUEUE


def test_queue_by_priority():
    q = TicketQueue()
    q.create_ticket("A", "Software", "P2")
    q.create_ticket("B", "Hardware", "P2")
    q.create_ticket("C", "Network", "P3")
    p2 = q.get_by_priority("P2")
    assert len(p2) == 2
