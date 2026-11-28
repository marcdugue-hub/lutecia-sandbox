"""Routes du back-office (sans authentification : usage pédagogique uniquement)."""
import sqlite3
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from ..db import get_db, now, rows
from ..queries import TICKET_SELECT, attach_items, get_ticket, ticket_messages
from ..schemas import (CustomerDetail, CustomerPage, Order, OrderPage, OrderStatus, OrderStatusUpdate, Ticket,
                       TicketPage, TicketReply, TicketStatus, TicketStatusUpdate)

router = APIRouter(prefix="/api/admin", tags=["Back-Office"])

REVENUE_SQL = "COALESCE(SUM(CASE WHEN o.status <> 'Annulée' THEN o.total_ht END), 0)"


# ---------------------------------------------------------------- Commandes
@router.get("/orders", response_model=OrderPage, summary="Liste des commandes (filtres : status, customer_id, recherche)")
def list_orders(
    status: Optional[OrderStatus] = None,
    customer_id: Optional[int] = None,
    search: Optional[str] = Query(None, description="Numéro de commande, société ou contact"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    db: sqlite3.Connection = Depends(get_db),
):
    where, params = [], []
    if status:
        where.append("o.status = ?")
        params.append(status)
    if customer_id:
        where.append("o.customer_id = ?")
        params.append(customer_id)
    if search:
        where.append("(o.order_number LIKE ? OR c.company_name LIKE ? OR c.contact_name LIKE ?)")
        params += [f"%{search}%"] * 3
    clause = ("WHERE " + " AND ".join(where)) if where else ""
    base = f"FROM orders o JOIN customers c ON c.id = o.customer_id {clause}"
    total = db.execute(f"SELECT COUNT(*) {base}", params).fetchone()[0]
    items = rows(db.execute(
        f"SELECT o.*, c.company_name, c.contact_name {base} ORDER BY o.created_at DESC LIMIT ? OFFSET ?",
        params + [page_size, (page - 1) * page_size],
    ))
    return {"items": attach_items(db, items), "total": total, "page": page, "page_size": page_size}


@router.patch("/orders/{order_id}/status", response_model=Order, summary="Mise à jour du statut d'une commande")
def update_order_status(order_id: int, body: OrderStatusUpdate, db: sqlite3.Connection = Depends(get_db)):
    cur = db.execute("UPDATE orders SET status = ? WHERE id = ?", (body.status, order_id))
    if cur.rowcount == 0:
        raise HTTPException(404, "Commande introuvable.")
    order = dict(db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone())
    return attach_items(db, [order])[0]


# ---------------------------------------------------------------- Clients
@router.get("/customers", response_model=CustomerPage, summary="Liste et recherche des clients")
def list_customers(
    search: Optional[str] = Query(None, description="Société, contact, e-mail ou ville"),
    sector: Optional[str] = None,
    with_orders: Optional[bool] = Query(None, description="true : clients ayant commandé ; false : comptes sans commande"),
    sort: str = Query("company_name", pattern="^(company_name|order_count|revenue_ht|created_at)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=500),
    db: sqlite3.Connection = Depends(get_db),
):
    where, params = [], []
    if search:
        where.append("(c.company_name LIKE ? OR c.contact_name LIKE ? OR c.email LIKE ? OR c.city LIKE ?)")
        params += [f"%{search}%"] * 4
    if sector:
        where.append("c.sector = ?")
        params.append(sector)
    clause = ("WHERE " + " AND ".join(where)) if where else ""
    having = ""
    if with_orders is True:
        having = "HAVING COUNT(o.id) > 0"
    elif with_orders is False:
        having = "HAVING COUNT(o.id) = 0"
    inner = f"""
        SELECT c.*, COUNT(o.id) AS order_count, {REVENUE_SQL} AS revenue_ht,
               (SELECT COUNT(*) FROM support_tickets t WHERE t.customer_id = c.id) AS ticket_count
        FROM customers c LEFT JOIN orders o ON o.customer_id = c.id
        {clause} GROUP BY c.id {having}"""
    total = db.execute(f"SELECT COUNT(*) FROM ({inner})", params).fetchone()[0]
    order = {"company_name": "company_name COLLATE NOCASE ASC", "order_count": "order_count DESC, revenue_ht DESC",
             "revenue_ht": "revenue_ht DESC", "created_at": "created_at DESC"}[sort]
    items = rows(db.execute(f"{inner} ORDER BY {order} LIMIT ? OFFSET ?", params + [page_size, (page - 1) * page_size]))
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.get("/customers/{customer_id}", response_model=CustomerDetail,
            summary="Fiche complète d'un client (profil, commandes, tickets et messages)")
def customer_detail(customer_id: int, db: sqlite3.Connection = Depends(get_db)):
    row = db.execute("SELECT * FROM customers WHERE id = ?", (customer_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "Client introuvable.")
    customer = dict(row)
    orders = attach_items(db, rows(db.execute(
        "SELECT * FROM orders WHERE customer_id = ? ORDER BY created_at DESC", (customer_id,))))
    tickets = rows(db.execute(TICKET_SELECT + " WHERE t.customer_id = ? ORDER BY t.created_at DESC", (customer_id,)))
    msgs = ticket_messages(db, [t["id"] for t in tickets])
    for t in tickets:
        t["answered"] = bool(t["answered"])
        t["messages"] = msgs[t["id"]]
    customer.update(
        orders=orders, tickets=tickets, order_count=len(orders),
        revenue_ht=round(sum(o["total_ht"] for o in orders if o["status"] != "Annulée"), 2),
    )
    return customer


# ---------------------------------------------------------------- Tickets
@router.get("/tickets", response_model=TicketPage, summary="Liste des tickets (filtres : status, unanswered_only…)")
def list_tickets(
    status: Optional[TicketStatus] = None,
    unanswered_only: bool = Query(False, description="Uniquement les tickets dont le dernier message vient du client"),
    answered: Optional[bool] = Query(None, description="Filtre explicite répondu / non répondu"),
    customer_id: Optional[int] = None,
    sentiment: Optional[str] = None,
    search: Optional[str] = Query(None, description="Numéro, sujet, société ou contact"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    db: sqlite3.Connection = Depends(get_db),
):
    where, params = [], []
    if status:
        where.append("status = ?")
        params.append(status)
    if unanswered_only:
        answered = False
    if answered is not None:
        where.append("answered = ?")
        params.append(1 if answered else 0)
    if customer_id:
        where.append("customer_id = ?")
        params.append(customer_id)
    if sentiment:
        where.append("sentiment = ?")
        params.append(sentiment)
    if search:
        where.append("(ticket_number LIKE ? OR subject LIKE ? OR company_name LIKE ? OR contact_name LIKE ?)")
        params += [f"%{search}%"] * 4
    clause = ("WHERE " + " AND ".join(where)) if where else ""
    base = f"FROM ({TICKET_SELECT}) {clause}"
    total = db.execute(f"SELECT COUNT(*) {base}", params).fetchone()[0]
    items = rows(db.execute(f"SELECT * {base} ORDER BY updated_at DESC LIMIT ? OFFSET ?",
                            params + [page_size, (page - 1) * page_size]))
    for t in items:
        t["answered"] = bool(t["answered"])
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.get("/tickets/{ticket_id}", response_model=Ticket, summary="Détail d'un ticket et fil complet des messages")
def ticket_detail(ticket_id: int, db: sqlite3.Connection = Depends(get_db)):
    t = get_ticket(db, ticket_id)
    if t is None:
        raise HTTPException(404, "Ticket introuvable.")
    return t


@router.post("/tickets/{ticket_id}/reply", response_model=Ticket, status_code=201, summary="Ajout d'une réponse support")
def reply_ticket(ticket_id: int, body: TicketReply, db: sqlite3.Connection = Depends(get_db)):
    if not db.execute("SELECT 1 FROM support_tickets WHERE id = ?", (ticket_id,)).fetchone():
        raise HTTPException(404, "Ticket introuvable.")
    ts = now()
    db.execute("INSERT INTO ticket_messages (ticket_id, sender_type, content, created_at) VALUES (?, 'support', ?, ?)",
               (ticket_id, body.content.strip(), ts))
    if body.status:
        db.execute("UPDATE support_tickets SET status = ?, updated_at = ? WHERE id = ?", (body.status, ts, ticket_id))
    else:
        db.execute("UPDATE support_tickets SET updated_at = ? WHERE id = ?", (ts, ticket_id))
    return get_ticket(db, ticket_id)


@router.patch("/tickets/{ticket_id}/status", response_model=Ticket, summary="Changement de statut du ticket")
def update_ticket_status(ticket_id: int, body: TicketStatusUpdate, db: sqlite3.Connection = Depends(get_db)):
    cur = db.execute("UPDATE support_tickets SET status = ?, updated_at = ? WHERE id = ?", (body.status, now(), ticket_id))
    if cur.rowcount == 0:
        raise HTTPException(404, "Ticket introuvable.")
    return get_ticket(db, ticket_id)
