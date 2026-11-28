"""Agrégations du tableau de bord (6 derniers mois, ventilation mensuelle)."""
import sqlite3
from datetime import date, datetime

from fastapi import APIRouter, Depends, Query

from ..db import PARIS, get_db, rows
from ..queries import TICKET_SELECT, ttc

router = APIRouter(prefix="/api/admin", tags=["Back-Office"])

CATEGORIES = ["Accompagnement", "Plateforme IA", "Formation", "Conseil"]


def _month_starts(months: int) -> list[date]:
    today = datetime.now(PARIS).date()
    y, m = today.year, today.month
    out = []
    for _ in range(months):
        out.append(date(y, m, 1))
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    return out[::-1]


@router.get("/dashboard", summary="Agrégations sur les derniers mois (par mois, catégorie et produit ; CA € HT/TTC)")
def dashboard(months: int = Query(6, ge=1, le=24), db: sqlite3.Connection = Depends(get_db)):
    starts = _month_starts(months)
    start = starts[0].isoformat()
    period = "o.created_at >= ?"

    k = db.execute(
        f"""SELECT COUNT(*) AS orders_count,
                   SUM(o.status = 'Annulée') AS cancelled_count,
                   COALESCE(SUM(CASE WHEN o.status <> 'Annulée' THEN o.total_ht END), 0) AS revenue_ht
            FROM orders o WHERE {period}""", (start,)).fetchone()
    valid = k["orders_count"] - (k["cancelled_count"] or 0)
    kpis = {
        "revenue_ht": round(k["revenue_ht"], 2),
        "revenue_ttc": ttc(k["revenue_ht"]),
        "orders_count": k["orders_count"],
        "cancelled_count": k["cancelled_count"] or 0,
        "average_basket_ht": round(k["revenue_ht"] / valid, 2) if valid else 0,
        "cancellation_rate": round((k["cancelled_count"] or 0) / k["orders_count"], 4) if k["orders_count"] else 0,
    }

    monthly_rows = {r["month"]: r for r in rows(db.execute(
        f"""SELECT substr(o.created_at, 1, 7) AS month, COUNT(*) AS orders,
                   SUM(o.status = 'Annulée') AS cancelled,
                   COALESCE(SUM(CASE WHEN o.status <> 'Annulée' THEN o.total_ht END), 0) AS revenue_ht
            FROM orders o WHERE {period} GROUP BY month""", (start,)))}
    monthly = []
    for s in starts:
        key = s.strftime("%Y-%m")
        r = monthly_rows.get(key, {"orders": 0, "cancelled": 0, "revenue_ht": 0})
        monthly.append({"month": key, "orders": r["orders"], "cancelled": r["cancelled"] or 0,
                        "revenue_ht": round(r["revenue_ht"], 2), "revenue_ttc": ttc(r["revenue_ht"])})

    # Hors commandes annulées : volume (nb de commandes et quantités) et CA par catégorie / produit
    line_filter = f"{period} AND o.status <> 'Annulée'"
    by_cat = {r["category"]: r for r in rows(db.execute(
        f"""SELECT p.category, COUNT(DISTINCT o.id) AS orders, SUM(oi.quantity) AS quantity, SUM(oi.subtotal_ht) AS revenue_ht
            FROM order_items oi JOIN orders o ON o.id = oi.order_id JOIN products p ON p.id = oi.product_id
            WHERE {line_filter} GROUP BY p.category""", (start,)))}
    by_category = [{"category": c, "orders": by_cat.get(c, {}).get("orders", 0), "quantity": by_cat.get(c, {}).get("quantity", 0),
                    "revenue_ht": round(by_cat.get(c, {}).get("revenue_ht", 0) or 0, 2)} for c in CATEGORIES]

    by_product = rows(db.execute(
        f"""SELECT p.id AS product_id, p.name, p.category, p.unit_label,
                   COUNT(DISTINCT oi.order_id) AS orders, COALESCE(SUM(oi.quantity), 0) AS quantity,
                   ROUND(COALESCE(SUM(oi.subtotal_ht), 0), 2) AS revenue_ht
            FROM products p
            LEFT JOIN order_items oi ON oi.product_id = p.id
                 AND oi.order_id IN (SELECT o.id FROM orders o WHERE {line_filter})
            GROUP BY p.id ORDER BY p.id""", (start,)))

    mbc = rows(db.execute(
        f"""SELECT substr(o.created_at, 1, 7) AS month, p.category, ROUND(SUM(oi.subtotal_ht), 2) AS revenue_ht
            FROM order_items oi JOIN orders o ON o.id = oi.order_id JOIN products p ON p.id = oi.product_id
            WHERE {line_filter} GROUP BY month, p.category ORDER BY month""", (start,)))

    support = db.execute(
        f"""SELECT COUNT(*) AS total, SUM(status <> 'Terminé') AS open,
                   SUM(status <> 'Terminé' AND answered = 0) AS unanswered,
                   SUM(status <> 'Terminé' AND sentiment IN ('Mécontent', 'Critique')) AS open_at_risk
            FROM ({TICKET_SELECT})""").fetchone()

    return {
        "period": {"start": start, "months": months},
        "kpis": kpis,
        "monthly": monthly,
        "by_category": by_category,
        "by_product": by_product,
        "monthly_by_category": mbc,
        "support": {k: support[k] or 0 for k in ("total", "open", "unanswered", "open_at_risk")},
    }
