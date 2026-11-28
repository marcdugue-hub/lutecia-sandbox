"""Requêtes SQL partagées entre les routes."""
import sqlite3
from collections import defaultdict
from typing import Optional

from .config import VAT_RATE

# Un ticket est « répondu » quand le dernier message du fil vient du support.
TICKET_SELECT = """
SELECT t.id, t.ticket_number, t.customer_id, c.company_name, c.contact_name,
       t.order_id, o.order_number, t.subject, t.status, t.sentiment, t.created_at, t.updated_at,
       (SELECT COUNT(*) FROM ticket_messages m WHERE m.ticket_id = t.id) AS message_count,
       COALESCE((SELECT m.sender_type = 'support' FROM ticket_messages m
                 WHERE m.ticket_id = t.id ORDER BY m.created_at DESC, m.id DESC LIMIT 1), 0) AS answered
FROM support_tickets t
JOIN customers c ON c.id = t.customer_id
LEFT JOIN orders o ON o.id = t.order_id
"""


def ttc(amount_ht: float) -> float:
    return round(amount_ht * (1 + VAT_RATE), 2)


def attach_items(db: sqlite3.Connection, orders: list[dict]) -> list[dict]:
    """Ajoute à chaque commande la liste de ses lignes."""
    if not orders:
        return orders
    ids = [o["id"] for o in orders]
    marks = ",".join("?" * len(ids))
    items = defaultdict(list)
    for r in db.execute(
        f"""SELECT oi.order_id, oi.product_id, p.name AS product_name, p.category,
                   oi.quantity, oi.unit_price_ht, oi.subtotal_ht
            FROM order_items oi JOIN products p ON p.id = oi.product_id
            WHERE oi.order_id IN ({marks}) ORDER BY oi.id""",
        ids,
    ):
        d = dict(r)
        items[d.pop("order_id")].append(d)
    for o in orders:
        o["items"] = items.get(o["id"], [])
    return orders


def ticket_messages(db: sqlite3.Connection, ticket_ids: list[int]) -> dict[int, list[dict]]:
    out = defaultdict(list)
    if not ticket_ids:
        return out
    marks = ",".join("?" * len(ticket_ids))
    for r in db.execute(
        f"""SELECT id, ticket_id, sender_type, content, created_at FROM ticket_messages
            WHERE ticket_id IN ({marks}) ORDER BY created_at, id""",
        ticket_ids,
    ):
        d = dict(r)
        out[d.pop("ticket_id")].append(d)
    return out


def get_ticket(db: sqlite3.Connection, ticket_id: int) -> Optional[dict]:
    row = db.execute(TICKET_SELECT + " WHERE t.id = ?", (ticket_id,)).fetchone()
    if row is None:
        return None
    t = dict(row)
    t["answered"] = bool(t["answered"])
    t["messages"] = ticket_messages(db, [ticket_id])[ticket_id]
    return t


def next_order_number(db: sqlite3.Connection, year: int) -> str:
    row = db.execute(
        "SELECT MAX(CAST(substr(order_number, 10) AS INTEGER)) FROM orders WHERE order_number LIKE ?",
        (f"CMD-{year}-%",),
    ).fetchone()
    return f"CMD-{year}-{(row[0] or 0) + 1:04d}"


def next_ticket_number(db: sqlite3.Connection) -> str:
    row = db.execute("SELECT MAX(CAST(substr(ticket_number, 5) AS INTEGER)) FROM support_tickets").fetchone()
    return f"TCK-{(row[0] or 0) + 1:04d}"
