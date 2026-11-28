"""Routes de la vitrine : catalogue, connexion client, commandes et service client."""
import sqlite3

from fastapi import APIRouter, Depends, HTTPException

from ..db import get_db, now, rows
from ..queries import attach_items, get_ticket, next_order_number, next_ticket_number, ttc
from ..schemas import (CreateOrderRequest, CreateTicketRequest, Customer, LoginRequest, Order, Product,
                       RegisterRequest, Ticket)

router = APIRouter(prefix="/api", tags=["Vitrine & Auth"])


@router.get("/products", response_model=list[Product], summary="Liste du catalogue")
def list_products(db: sqlite3.Connection = Depends(get_db)):
    products = rows(db.execute("SELECT * FROM products ORDER BY id"))
    for p in products:
        p["unit_price_ttc"] = ttc(p["unit_price_ht"])
    return products


@router.post("/auth/login", response_model=Customer, summary="Connexion client par e-mail (sans mot de passe)")
def login(body: LoginRequest, db: sqlite3.Connection = Depends(get_db)):
    row = db.execute("SELECT * FROM customers WHERE lower(email) = lower(?)", (body.email,)).fetchone()
    if row is None:
        raise HTTPException(404, "Aucun compte n'est associé à cette adresse e-mail.")
    return dict(row)


@router.post("/auth/register", response_model=Customer, status_code=201, summary="Création rapide de compte client")
def register(body: RegisterRequest, db: sqlite3.Connection = Depends(get_db)):
    if db.execute("SELECT 1 FROM customers WHERE lower(email) = lower(?)", (body.email,)).fetchone():
        raise HTTPException(409, "Un compte existe déjà avec cette adresse e-mail.")
    cur = db.execute(
        """INSERT INTO customers (company_name, contact_name, job_title, email, sector, city, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (body.company_name.strip(), body.contact_name.strip(), body.job_title, body.email.lower(),
         body.sector, body.city, now()),
    )
    return dict(db.execute("SELECT * FROM customers WHERE id = ?", (cur.lastrowid,)).fetchone())


@router.get("/customers/{customer_id}/orders", response_model=list[Order], summary="Commandes d'un client connecté")
def customer_orders(customer_id: int, db: sqlite3.Connection = Depends(get_db)):
    if not db.execute("SELECT 1 FROM customers WHERE id = ?", (customer_id,)).fetchone():
        raise HTTPException(404, "Client introuvable.")
    orders = rows(db.execute("SELECT * FROM orders WHERE customer_id = ? ORDER BY created_at DESC", (customer_id,)))
    return attach_items(db, orders)


@router.post("/orders", response_model=Order, status_code=201, summary="Création d'une commande depuis le panier")
def create_order(body: CreateOrderRequest, db: sqlite3.Connection = Depends(get_db)):
    if not db.execute("SELECT 1 FROM customers WHERE id = ?", (body.customer_id,)).fetchone():
        raise HTTPException(404, "Client introuvable.")
    prices = {r["id"]: r["unit_price_ht"] for r in db.execute("SELECT id, unit_price_ht FROM products")}
    lines = {}
    for line in body.items:
        if line.product_id not in prices:
            raise HTTPException(422, f"Produit {line.product_id} inconnu.")
        lines[line.product_id] = lines.get(line.product_id, 0) + line.quantity
    total_ht = round(sum(prices[p] * q for p, q in lines.items()), 2)
    created = now()
    number = next_order_number(db, int(created[:4]))
    cur = db.execute(
        """INSERT INTO orders (order_number, customer_id, status, total_ht, total_ttc, created_at)
           VALUES (?, ?, 'En attente de validation', ?, ?, ?)""",
        (number, body.customer_id, total_ht, ttc(total_ht), created),
    )
    order_id = cur.lastrowid
    db.executemany(
        "INSERT INTO order_items (order_id, product_id, quantity, unit_price_ht, subtotal_ht) VALUES (?, ?, ?, ?, ?)",
        [(order_id, p, q, prices[p], round(prices[p] * q, 2)) for p, q in lines.items()],
    )
    order = dict(db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone())
    return attach_items(db, [order])[0]


@router.post("/tickets", response_model=Ticket, status_code=201,
             summary="Création d'un ticket depuis le formulaire Service Client (compte requis)")
def create_ticket(body: CreateTicketRequest, db: sqlite3.Connection = Depends(get_db)):
    if body.customer_id is not None:
        row = db.execute("SELECT id FROM customers WHERE id = ?", (body.customer_id,)).fetchone()
    elif body.email:
        row = db.execute("SELECT id FROM customers WHERE lower(email) = lower(?)", (body.email,)).fetchone()
    else:
        raise HTTPException(422, "Indiquez un client connecté ou l'e-mail d'un compte existant.")
    if row is None:
        raise HTTPException(404, "Aucun compte client trouvé : créez un compte pour écrire au service client.")
    customer_id = row["id"]
    if body.order_id is not None and not db.execute(
        "SELECT 1 FROM orders WHERE id = ? AND customer_id = ?", (body.order_id, customer_id)
    ).fetchone():
        raise HTTPException(422, "Cette commande n'appartient pas à ce client.")
    created = now()
    cur = db.execute(
        """INSERT INTO support_tickets (ticket_number, customer_id, order_id, subject, status, sentiment, created_at, updated_at)
           VALUES (?, ?, ?, ?, 'Nouveau', NULL, ?, ?)""",
        (next_ticket_number(db), customer_id, body.order_id, body.subject.strip(), created, created),
    )
    db.execute(
        "INSERT INTO ticket_messages (ticket_id, sender_type, content, created_at) VALUES (?, 'client', ?, ?)",
        (cur.lastrowid, body.message.strip(), created),
    )
    return get_ticket(db, cur.lastrowid)
