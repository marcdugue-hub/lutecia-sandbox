-- Schéma de la base LutecIA Consulting (SQLite 3)
-- Dates au format texte ISO « AAAA-MM-JJ HH:MM:SS » (heure de Paris).

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS customers (
    id            INTEGER PRIMARY KEY,
    company_name  TEXT    NOT NULL,
    contact_name  TEXT    NOT NULL,
    job_title     TEXT,
    email         TEXT    NOT NULL UNIQUE,
    sector        TEXT,
    city          TEXT,
    created_at    DATETIME NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    id             INTEGER PRIMARY KEY,
    category       TEXT    NOT NULL CHECK (category IN ('Accompagnement', 'Plateforme IA', 'Formation', 'Conseil')),
    name           TEXT    NOT NULL,
    description    TEXT    NOT NULL,
    unit_price_ht  REAL    NOT NULL,          -- prix facturé par unité (remise incluse)
    unit_label     TEXT    NOT NULL CHECK (unit_label IN ('an', 'siège / an', 'session', 'jour')),
    undiscounted_price_ht REAL,              -- prix avant remise, s'il y en a une
    pricing_note   TEXT                       -- détail du calcul du prix
);

CREATE TABLE IF NOT EXISTS orders (
    id            INTEGER PRIMARY KEY,
    order_number  TEXT    NOT NULL UNIQUE,
    customer_id   INTEGER NOT NULL REFERENCES customers(id),
    status        TEXT    NOT NULL CHECK (status IN ('En attente de validation', 'Validée', 'En cours de livraison', 'Terminée', 'Annulée')),
    total_ht      REAL    NOT NULL,
    total_ttc     REAL    NOT NULL,
    created_at    DATETIME NOT NULL
);

CREATE TABLE IF NOT EXISTS order_items (
    id             INTEGER PRIMARY KEY,
    order_id       INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id     INTEGER NOT NULL REFERENCES products(id),
    quantity       INTEGER NOT NULL CHECK (quantity > 0),
    unit_price_ht  REAL    NOT NULL,
    subtotal_ht    REAL    NOT NULL
);

CREATE TABLE IF NOT EXISTS support_tickets (
    id             INTEGER PRIMARY KEY,
    ticket_number  TEXT    NOT NULL UNIQUE,
    customer_id    INTEGER NOT NULL REFERENCES customers(id),
    order_id       INTEGER REFERENCES orders(id),
    subject        TEXT    NOT NULL,
    status         TEXT    NOT NULL CHECK (status IN ('Nouveau', 'En cours', 'En attente', 'Terminé')),
    sentiment      TEXT    CHECK (sentiment IN ('Positif', 'Neutre', 'Inquiet', 'Mécontent', 'Critique')),
    created_at     DATETIME NOT NULL,
    updated_at     DATETIME NOT NULL
);

CREATE TABLE IF NOT EXISTS ticket_messages (
    id           INTEGER PRIMARY KEY,
    ticket_id    INTEGER NOT NULL REFERENCES support_tickets(id) ON DELETE CASCADE,
    sender_type  TEXT    NOT NULL CHECK (sender_type IN ('client', 'support')),
    content      TEXT    NOT NULL,
    created_at   DATETIME NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_orders_customer   ON orders(customer_id);
CREATE INDEX IF NOT EXISTS idx_orders_created    ON orders(created_at);
CREATE INDEX IF NOT EXISTS idx_items_order       ON order_items(order_id);
CREATE INDEX IF NOT EXISTS idx_tickets_customer  ON support_tickets(customer_id);
CREATE INDEX IF NOT EXISTS idx_tickets_status    ON support_tickets(status);
CREATE INDEX IF NOT EXISTS idx_messages_ticket   ON ticket_messages(ticket_id);
