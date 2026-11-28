"""Construit la base SQLite `data/lutecia.db` à partir du corpus et du plan déterministe.

Les dates sont recalculées par rapport au jour d'exécution : la base paraît toujours
récente (le tableau de bord porte sur les 6 derniers mois).

Usage :
    python3 tools/seed.py                     # date du jour
    python3 tools/seed.py --date 2026-11-28   # date de référence imposée
    python3 tools/seed.py --db /chemin/autre.db
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import PRODUCTS, PRODUCTS_BY_ID, VAT_RATE  # noqa: E402
from plan import build_plan  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "backend" / "schema.sql"
CORPUS = ROOT / "data" / "corpus" / "tickets_corpus.json"
PARIS = ZoneInfo("Europe/Paris")
FMT = "%Y-%m-%d %H:%M:%S"


def _stable(key: str) -> float:
    """Nombre pseudo-aléatoire stable dans [0, 1) dérivé d'une clé."""
    return int(hashlib.sha1(key.encode()).hexdigest()[:8], 16) / 0x100000000


class Clock:
    def __init__(self, reference: datetime):
        self.now = reference

    def at(self, days_ago: float, hour: float, key: str, weekend_shift: bool = True) -> datetime:
        day = (self.now - timedelta(days=days_ago)).date()
        if weekend_shift and day.weekday() >= 5 and _stable(key) < 0.88:
            day -= timedelta(days=day.weekday() - 4)  # samedi/dimanche -> vendredi
        minutes = int((hour % 1) * 60)
        seconds = int(_stable(key + "s") * 60)
        dt = datetime.combine(day, time(int(hour), minutes, seconds))
        while dt > self.now:
            dt -= timedelta(days=1)
        return dt


def seed(db_path: Path, reference: datetime, allow_missing: bool = False) -> None:
    plan = build_plan()
    corpus = json.loads(CORPUS.read_text(encoding="utf-8")) if CORPUS.exists() else {}
    missing = [t["ticket_key"] for t in plan["tickets"] if t["ticket_key"] not in corpus]
    if missing and not allow_missing:
        sys.exit(f"{len(missing)} tickets absents du corpus (ex. {missing[:3]}). Utiliser --allow-missing pour tester.")

    clock = Clock(reference)
    if db_path.exists():
        db_path.unlink()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(db_path)
    db.executescript(SCHEMA.read_text(encoding="utf-8"))

    db.executemany(
        """INSERT INTO products (id, category, name, description, unit_price_ht, unit_label, undiscounted_price_ht, pricing_note)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        [(p["id"], p["category"], p["name"], p["description"], p["unit_price_ht"], p["unit_label"],
          p["undiscounted_price_ht"], p["pricing_note"]) for p in PRODUCTS],
    )

    order_dt = {idx: clock.at(o["days_ago"], o["hour"], f"o{idx}") for idx, o in enumerate(plan["orders"])}

    # Horodatage des fils de discussion (le dernier message précède la date de référence)
    threads = []
    for t in plan["tickets"]:
        start = clock.at(t["days_ago"], t["hour"], t["ticket_key"])
        stamps, cur = [], start
        for g in t["gaps_hours"]:
            cur = cur + timedelta(hours=g)
            stamps.append(cur)
        overflow = stamps[-1] - (reference - timedelta(minutes=5))
        if overflow > timedelta(0):
            stamps = [s - overflow for s in stamps]
        threads.append((stamps[0], t, stamps))
        # Une commande précède toujours les tickets qui la concernent
        idx = t["order_idx"]
        if idx is not None and order_dt[idx] >= stamps[0]:
            order_dt[idx] = stamps[0] - timedelta(hours=2 + 30 * _stable(t["ticket_key"] + "o"))
    threads.sort(key=lambda x: (x[0], x[1]["ticket_key"]))

    # Clients : le compte est créé avant sa première commande et son premier message
    first_activity = {}
    for idx, o in enumerate(plan["orders"]):
        cid = o["customer_id"]
        first_activity[cid] = min(first_activity.get(cid, order_dt[idx]), order_dt[idx])
    for start, t, _ in threads:
        cid = t["customer_id"]
        first_activity[cid] = min(first_activity.get(cid, start), start)
    for cust, acc in zip(plan["customers"], plan["accounts"]):
        created = clock.at(acc["created_days_ago"], acc["created_hour"], f"c{acc['id']}")
        first = first_activity.get(acc["id"])
        if first is not None and created >= first:
            created = first - timedelta(hours=3 + 48 * _stable(f"c{acc['id']}x"))
        db.execute(
            """INSERT INTO customers (id, company_name, contact_name, job_title, email, sector, city, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (acc["id"], cust["company_name"], cust["contact_name"], cust["job_title"], cust["email"],
             cust["sector"], cust["city"], created.strftime(FMT)),
        )

    # Commandes : numérotées dans l'ordre chronologique, séquence remise à zéro chaque année
    dated =[(order_dt[idx], idx, o) for idx, o in enumerate(plan["orders"])]
    dated.sort(key=lambda x: (x[0], x[1]))
    order_ids, order_numbers, per_year = {}, {}, {}
    for order_id, (dt, idx, o) in enumerate(dated, start=1):
        per_year[dt.year] = per_year.get(dt.year, 0) + 1
        number = f"CMD-{dt.year}-{per_year[dt.year]:04d}"
        total_ht = round(sum(PRODUCTS_BY_ID[i["product_id"]]["unit_price_ht"] * i["quantity"] for i in o["items"]), 2)
        db.execute(
            "INSERT INTO orders (id, order_number, customer_id, status, total_ht, total_ttc, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (order_id, number, o["customer_id"], o["status"], total_ht, round(total_ht * (1 + VAT_RATE), 2), dt.strftime(FMT)),
        )
        for it in o["items"]:
            price = PRODUCTS_BY_ID[it["product_id"]]["unit_price_ht"]
            db.execute(
                "INSERT INTO order_items (order_id, product_id, quantity, unit_price_ht, subtotal_ht) VALUES (?, ?, ?, ?, ?)",
                (order_id, it["product_id"], it["quantity"], price, round(price * it["quantity"], 2)),
            )
        order_ids[idx], order_numbers[idx] = order_id, number

    # Tickets et messages
    for n, (_, t, stamps) in enumerate(threads, start=1):
        entry = corpus.get(t["ticket_key"]) or {
            "subject": f"[à générer] {t['topic'] or t['scenario']}",
            "messages": [{"sender": s, "content": "(message non généré)"} for s in t["message_senders"]],
        }
        order_number = order_numbers.get(t["order_idx"], "")
        status = "Terminé" if t["status"] == "Terminé sans réponse" else t["status"]
        cur = db.execute(
            """INSERT INTO support_tickets (ticket_number, customer_id, order_id, subject, status, sentiment, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (f"TCK-{n:04d}", t["customer_id"], order_ids.get(t["order_idx"]),
             entry["subject"].replace("{order_number}", order_number).strip(), status, t["sentiment"],
             stamps[0].strftime(FMT), stamps[-1].strftime(FMT)),
        )
        for msg, ts in zip(entry["messages"], stamps):
            db.execute(
                "INSERT INTO ticket_messages (ticket_id, sender_type, content, created_at) VALUES (?, ?, ?, ?)",
                (cur.lastrowid, msg["sender"], msg["content"].replace("{order_number}", order_number).strip(), ts.strftime(FMT)),
            )

    db.commit()
    counts = {t: db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
              for t in ("customers", "orders", "order_items", "support_tickets", "ticket_messages")}
    db.close()
    print(f"Base créée : {db_path} (référence {reference:%d/%m/%Y %H:%M})")
    for table, c in counts.items():
        print(f"  {table:<16} {c:>6}")
    if missing:
        print(f"  attention : {len(missing)} tickets sans texte (corpus incomplet)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--date", help="date de référence AAAA-MM-JJ (défaut : aujourd'hui)")
    ap.add_argument("--db", default=str(ROOT / "data" / "lutecia.db"), help="chemin de la base à créer")
    ap.add_argument("--allow-missing", action="store_true", help="accepter un corpus de tickets incomplet")
    args = ap.parse_args()
    ref = datetime.now(PARIS).replace(tzinfo=None, microsecond=0)
    if args.date and date.fromisoformat(args.date) < ref.date():
        ref = datetime.combine(date.fromisoformat(args.date), time(18, 0))
    seed(Path(args.db), ref, args.allow_missing)
