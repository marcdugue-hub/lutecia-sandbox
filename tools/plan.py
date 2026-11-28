"""Planification déterministe des commandes et des tickets.

Ce module applique les contraintes chiffrées du PRD (répartition des commandes par
client, statuts, volumes de tickets…) à partir de la liste des clients. Il ne
contient aucune date absolue : tout est exprimé en « jours avant la date du seed »,
ce qui permet à `seed.py` de recaler la base sur la date du jour.

Le générateur aléatoire est initialisé avec une graine fixe : deux exécutions
donnent exactement le même plan, ce qui garantit la correspondance entre le plan
et le corpus de tickets rédigé une fois pour toutes (`data/corpus/tickets_corpus.json`).
"""
from __future__ import annotations

import json
import math
import random
import re
from pathlib import Path

from annex import ANNEX_CUSTOMERS, ANNEX_TICKETS, FORCED_ORDER_PRODUCTS, FORCED_ORDER_STATUS
from catalog import PRODUCTS_BY_ID
from generation_config import SUPPORT_TEAM

SEED = 20261128
ROOT = Path(__file__).resolve().parent.parent
CUSTOMERS_FILE = ROOT / "data" / "corpus" / "customers.json"

# Nombre de clients par nombre de commandes (PRD §6) : 1 214 clients, 2 233 commandes
ORDER_DISTRIBUTION = {1: 643, 2: 340, 3: 121, 4: 55, 5: 28, 6: 13, 7: 7, 8: 4, 9: 2, 10: 1}
PROSPECTS = 150            # comptes créés sans commande (questions avant-vente via le service client)
TARGET_TICKETS = 2000
HORIZON_DAYS = 365

STATUS_SHARES = [          # hors annulations, du plus récent au plus ancien
    ("En attente de validation", 0.05),
    ("Validée", 0.08),
    ("En cours de livraison", 0.15),
]
CANCEL_SHARE = 0.07

# ---------------------------------------------------------------------------
# Thèmes de tickets (le rédacteur s'en inspire librement)
# ---------------------------------------------------------------------------
TOPICS = {
    "Accompagnement": [
        "planning des prochaines journées d'intervention", "demande de changement de consultant",
        "compte rendu de la dernière journée non reçu", "ajout de participants au-delà de dix personnes",
        "report d'une journée d'intervention", "demande de point d'étape avec la direction",
        "détail des jours consommés sur la facture", "liste des livrables attendus en fin de mission",
        "prolongation de l'accompagnement de quelques semaines", "passage de certaines journées en distanciel",
        "confidentialité des documents internes partagés avec le consultant", "outils d'IA utilisés pendant les ateliers et licences nécessaires",
        "badge d'accès et accueil du consultant sur site", "choix des cas d'usage à traiter en priorité",
        "retour mitigé d'une équipe après un atelier", "règles d'usage de l'IA à rédiger avec le consultant",
    ],
    "Veillautomatix": [
        "trop d'alertes peu pertinentes", "paramétrage des thématiques de veille", "ajout d'utilisateurs",
        "connexion SSO impossible", "synthèse hebdomadaire non reçue", "export PDF des synthèses",
        "alerte sur une vulnérabilité qui ne concerne pas leur parc", "source sectorielle manquante",
        "conditions de renouvellement de l'abonnement", "facture annuelle et bon de commande",
        "synthèses en anglais alors qu'ils les veulent en français", "envoi des alertes dans leur messagerie d'équipe",
        "accès par API pour alimenter leur SIEM", "retard dans la publication des alertes critiques",
    ],
    "Absolutelegix": [
        "classification d'un système dans le registre EU AI Act", "registre d'information des prestataires TIC (DORA)",
        "qualification entité essentielle ou importante au titre de NIS2", "déclaration d'applicabilité ISO 27001",
        "préparation de la revue de direction ISO 9001", "date de prise en compte d'une nouvelle exigence réglementaire",
        "gestion des droits des utilisateurs", "export du plan d'action conformité", "pièces justificatives pour un audit",
        "interprétation d'une obligation des déployeurs de systèmes à haut risque", "renouvellement de la licence",
        "localisation de l'hébergement des données", "import d'un référentiel de contrôles interne",
        "notification d'incident majeur TIC et délais DORA", "suivi des exigences ACPR sur l'externalisation",
    ],
    "Formation": [
        "convocation et horaires de la session", "programme détaillé pour validation interne", "prise en charge par l'OPCO",
        "attestation de fin de formation", "accès aux supports après la session", "accessibilité pour un participant en situation de handicap",
        "organisation de la session en intra dans leurs locaux", "report de la session à une date ultérieure",
        "session à distance : outil de visioconférence", "prérequis pour les participants", "questionnaire d'évaluation à chaud",
        "remplacement d'un participant inscrit", "lieu de la formation et accès", "certification Qualiopi pour le dossier de financement",
        "exercices pratiques adaptés à leur métier",
    ],
    "Conseil": [
        "précisions sur le devis", "réunion de cadrage", "format du rapport de mission", "planning de la mission",
        "accord de confidentialité à signer", "facturation par jalons", "ajout de jours supplémentaires",
        "profil de l'expert proposé", "restitution devant le comité de direction", "analyse d'impact sur un projet en cours",
    ],
    "Général": [
        "changement d'adresse de facturation", "changement d'interlocuteur principal", "accès à l'espace client",
        "demande liée aux données personnelles (RGPD)", "dépôt de facture sur Chorus Pro", "mise à jour du SIRET et des mentions légales",
        "demande de rappel téléphonique", "demande de références clients dans leur secteur",
    ],
    "Avant-vente": [
        "différences entre À l'aise IA Bronze, Gold et Platinium", "démonstration d'Absolutelegix", "démonstration de Veillautomatix",
        "tarifs pour une collectivité ou un établissement public", "éligibilité des formations à un financement OPCO",
        "références dans leur secteur", "délai de démarrage d'un accompagnement", "conditions générales de vente et modalités de paiement",
        "devis pour une prestation sur mesure", "formation en intra pour une quinzaine de personnes", "compatibilité SSO des plateformes",
        "hébergement des données en France", "accompagnement pour la mise en conformité EU AI Act", "préparation à DORA pour une petite structure",
        "choix du niveau de formation adapté à leurs équipes",
    ],
    "Annulation": [
        "report budgétaire décidé par la direction", "gel des dépenses en attendant la clôture des comptes",
        "changement de priorités après l'arrivée d'une nouvelle direction", "commande passée en double par erreur",
        "erreur sur l'offre commandée", "insatisfaction après les premières journées", "projet abandonné en interne",
        "rachat de l'entreprise par un groupe qui a ses propres prestataires", "choix d'un autre prestataire après appel d'offres",
        "délai de démarrage trop long", "désaccord sur le périmètre de la prestation", "dates proposées incompatibles avec leur activité",
    ],
}

REGISTERS = {
    "Positif": ["cordial et chaleureux", "bref et sympathique", "posé et détaillé", "enthousiaste mais professionnel"],
    "Neutre": ["formel et structuré", "court et pressé, écrit depuis un téléphone", "factuel et précis", "cordial et détaillé", "un peu hésitant, pose plusieurs questions à la fois"],
    "Inquiet": ["poli mais soucieux", "formel, mentionne des enjeux pour sa hiérarchie", "pressé, demande une réponse rapide", "détaillé, liste les risques"],
    "Mécontent": ["sec et factuel", "agacé, relance", "formel et tendu", "ironique et déçu"],
    "Critique": ["très tendu, menace d'escalade", "formel et cassant, met en copie sa direction", "exaspéré, phrases courtes"],
}


def _weighted(rng: random.Random, items: list, weights: list):
    return rng.choices(items, weights=weights, k=1)[0]


def load_customers() -> list[dict]:
    return json.loads(CUSTOMERS_FILE.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Commandes
# ---------------------------------------------------------------------------
BASE_PRODUCT_WEIGHTS = {1: 14, 2: 10, 3: 4, 4: 9, 5: 9, 6: 18, 7: 12, 8: 5, 9: 10}
SECTOR_BOOST = {
    "Finance & Assurance": {5: 2.5, 9: 1.4},
    "Santé & Pharma": {5: 1.8, 6: 1.2},
    "Secteur Public": {6: 1.6, 1: 1.4, 3: 0.4, 4: 0.6},
    "ESN & Tech": {4: 1.8, 7: 1.4, 8: 1.5},
    "Industrie": {2: 1.4, 3: 1.5},
    "Énergie": {4: 1.3, 5: 1.3},
    "Conseil & Services": {6: 1.3, 9: 1.2},
}


def _quantity(rng: random.Random, pid: int) -> int:
    if pid == 1:
        return rng.choice([4, 6, 8, 8, 10, 12, 12, 16, 20, 24])
    if pid == 2:
        return 2 * rng.choice([4, 6, 8, 10, 12, 12, 16, 20])
    if pid == 3:
        return 4 * rng.choice([4, 6, 8, 8, 12, 16])
    if pid in (4, 5):
        return 1
    if pid in (6, 7, 8):
        return _weighted(rng, [1, 2, 3], [75, 18, 7])
    return rng.choice([2, 3, 3, 4, 5, 5, 6, 8, 10, 12, 15, 20])


# Sociétés commerciales (forme juridique dans la raison sociale) : jusqu'à 12 sièges sur les plateformes
LEGAL_FORM_RE = re.compile(r"\b(SA|SAS|SASU|SARL)\b")
SEATS_COMPANY = ([1, 2, 3, 4, 5, 6, 8, 10, 12], [16, 16, 14, 12, 10, 9, 8, 7, 8])
SEATS_OTHER = ([1, 2, 3], [55, 30, 15])


def _final_quantity(pid: int, drawn: int, cust: dict, cid: int, seq: int) -> int:
    """Quantité facturée selon le modèle tarifaire actuel.

    Le tirage aléatoire d'origine (`drawn`) est conservé pour ne pas décaler le générateur :
    le plan reste identique et chaque ticket du corpus correspond toujours à la même commande.
    """
    if pid in (1, 2, 3):          # accompagnement annuel : un engagement d'un an
        return 1
    if pid in (4, 5):             # plateformes : nombre de sièges
        local = random.Random(f"seats-{cid}-{seq}-{pid}")
        values, weights = SEATS_COMPANY if LEGAL_FORM_RE.search(cust["company_name"]) else SEATS_OTHER
        return local.choices(values, weights=weights, k=1)[0]
    return drawn


def _order_days(rng: random.Random, n: int) -> list[float]:
    """Dates de commande (en jours avant le seed) ; ~62 % sur les 6 derniers mois."""
    days = []
    for _ in range(n):
        if rng.random() < 0.62:
            d = rng.uniform(0.3, 182)
        else:
            d = rng.uniform(182, HORIZON_DAYS - 1)
        days.append(round(d, 4))
    return sorted(days, reverse=True)  # du plus ancien au plus récent


def _business_hour(rng: random.Random) -> float:
    return round(_weighted(rng, [rng.uniform(8, 12.5), rng.uniform(13.5, 18.5), rng.uniform(18.5, 21.5)], [48, 46, 6]), 3)


def plan_orders(rng: random.Random, customers: list[dict]) -> tuple[list[dict], list[dict]]:
    """Retourne (comptes enrichis, commandes)."""
    n_annex = len(ANNEX_CUSTOMERS)
    counts = [a["orders"] for a in ANNEX_CUSTOMERS]
    remaining = dict(ORDER_DISTRIBUTION)
    for c in counts:
        remaining[c] -= 1
    pool = [k for k, v in remaining.items() for _ in range(v)]
    others = list(range(n_annex, len(customers)))
    if len(others) != len(pool) + PROSPECTS:
        raise ValueError(f"{len(customers)} clients fournis, {n_annex + len(pool) + PROSPECTS} attendus")
    rng.shuffle(pool)
    order_counts = counts + pool + [0] * PROSPECTS
    # On mélange l'ordre des clients générés pour que les prospects soient répartis entre les secteurs
    shuffled = others[:]
    rng.shuffle(shuffled)
    assignment = {idx: order_counts[n_annex + i] for i, idx in enumerate(shuffled)}
    assignment.update({i: counts[i] for i in range(n_annex)})

    accounts, orders = [], []
    for idx, cust in enumerate(customers):
        n = assignment[idx]
        cid = idx + 1
        sector = cust["sector"]
        if n == 0:
            created = round(rng.uniform(2, 330), 4)
            accounts.append({"id": cid, "order_count": 0, "created_days_ago": created, "created_hour": _business_hour(rng)})
            continue
        days = _order_days(rng, n)
        if cid <= n_annex and n >= 6:
            # Les grands comptes de démonstration sont fidèles depuis longtemps : commandes étalées sur l'année
            days = sorted([round(HORIZON_DAYS * (i + rng.uniform(0.15, 0.85)) / n, 4) for i in range(n)], reverse=True)
        created = round(days[0] + rng.uniform(2, 45) + (rng.uniform(0, 500) if n >= 3 else 0), 4)
        accounts.append({"id": cid, "order_count": n, "created_days_ago": created, "created_hour": _business_hour(rng)})
        weights = dict(BASE_PRODUCT_WEIGHTS)
        for pid, boost in SECTOR_BOOST.get(sector, {}).items():
            weights[pid] *= boost
        preferred = ANNEX_CUSTOMERS[idx]["products"] if cid <= n_annex else None
        for seq, d in enumerate(days):
            forced = FORCED_ORDER_PRODUCTS.get(cid, {}).get(seq)
            if forced:
                pids = forced
            else:
                n_lines = _weighted(rng, [1, 2, 3], [70, 24, 6])
                candidates = preferred or list(weights)
                w = [weights[p] for p in candidates]
                pids = []
                for _ in range(n_lines):
                    p = _weighted(rng, candidates, w)
                    if p not in pids:
                        pids.append(p)
            items = [{"product_id": p, "quantity": _final_quantity(p, _quantity(rng, p), cust, cid, seq)} for p in pids]
            orders.append({
                "customer_id": cid, "seq": seq, "days_ago": d, "hour": _business_hour(rng),
                "items": items, "status": None,
            })

    _assign_order_status(rng, orders)
    return accounts, orders


def _assign_order_status(rng: random.Random, orders: list[dict]) -> None:
    total = len(orders)
    forced = {}
    for o in orders:
        st = FORCED_ORDER_STATUS.get(o["customer_id"], {}).get(o["seq"])
        if st:
            forced[id(o)] = st
            o["status"] = st
    n_annex = len(ANNEX_CUSTOMERS)
    # Annulations : réparties au hasard (hors comptes de démonstration), un peu plus fréquentes sur les grosses commandes
    n_cancel = round(total * CANCEL_SHARE) - sum(1 for s in forced.values() if s == "Annulée")
    cancellable = [o for o in orders if o["status"] is None and o["customer_id"] > n_annex]
    weights = [1.0 + 0.4 * len(o["items"]) for o in cancellable]
    chosen = set()
    while len(chosen) < n_cancel:
        o = rng.choices(cancellable, weights=weights, k=1)[0]
        chosen.add(id(o))
    for o in cancellable:
        if id(o) in chosen:
            o["status"] = "Annulée"
    # Autres statuts selon l'ancienneté (avec bruit) : les plus récentes sont en attente, les plus anciennes terminées
    rest = [o for o in orders if o["status"] is None]

    def key(o):
        long_running = any(i["product_id"] in (1, 2, 3, 4, 5) for i in o["items"])
        return o["days_ago"] * math.exp(rng.gauss(0, 0.35)) * (0.55 if long_running else 1.0)

    keyed = sorted(rest, key=key)
    pos = 0
    for status, share in STATUS_SHARES:
        n = round(total * share) - sum(1 for s in forced.values() if s == status)
        for o in keyed[pos:pos + n]:
            o["status"] = status
        pos += n
    for o in keyed[pos:]:
        o["status"] = "Terminée"


# ---------------------------------------------------------------------------
# Tickets
# ---------------------------------------------------------------------------
def _senders(rng: random.Random, status: str) -> list[str]:
    if status == "Terminé":
        return _weighted(rng, [["client", "support"], ["client", "support", "client"],
                               ["client", "support", "client", "support"], ["client", "support", "client", "support", "client"]],
                         [86, 7, 5, 2])
    if status == "Terminé sans réponse":
        return _weighted(rng, [["client"], ["client", "client"]], [65, 35])
    if status == "Nouveau":
        return _weighted(rng, [["client"], ["client", "client"]], [85, 15])
    if status == "En cours":
        return _weighted(rng, [["client", "support"], ["client", "support", "client"]], [40, 60])
    if status == "En attente":
        return _weighted(rng, [["client", "support"], ["client", "support", "client", "support"]], [70, 30])
    raise ValueError(status)


def _gaps(rng: random.Random, senders: list[str], sentiment: str) -> list[float]:
    """Délais en heures entre chaque message et le précédent (0 pour le premier)."""
    gaps = [0.0]
    for prev, cur in zip(senders, senders[1:]):
        if cur == "support":
            fast = sentiment in ("Critique", "Mécontent")
            g = _weighted(rng, [rng.uniform(0.3, 4), rng.uniform(4, 26), rng.uniform(26, 72)], [50, 38, 12] if not fast else [70, 25, 5])
        elif prev == "client":
            g = rng.uniform(24, 120)        # relance du client sans réponse
        else:
            g = _weighted(rng, [rng.uniform(0.5, 8), rng.uniform(8, 96)], [55, 45])
        gaps.append(round(g, 3))
    return gaps


def _human_delay(hours: float) -> str:
    if hours < 1:
        return "moins d'une heure"
    if hours < 20:
        return f"environ {round(hours)} heure{'s' if round(hours) > 1 else ''}"
    days = round(hours / 24)
    return "le lendemain" if days <= 1 else f"{days} jours"


def _topic_category(pids: list[int]) -> str:
    cat_by_pid = {1: "Accompagnement", 2: "Accompagnement", 3: "Accompagnement", 4: "Veillautomatix",
                  5: "Absolutelegix", 6: "Formation", 7: "Formation", 8: "Formation", 9: "Conseil"}
    return cat_by_pid[pids[0]]


def _order_label(order: dict) -> list[str]:
    out = []
    for it in order["items"]:
        p = PRODUCTS_BY_ID[it["product_id"]]
        q = it["quantity"]
        if p["unit_label"] == "jour":
            out.append(f"{p['name']} ({q} jours)")
        elif p["unit_label"] == "session":
            out.append(f"{p['name']} ({q} session{'s' if q > 1 else ''})")
        elif p["unit_label"] == "an":
            out.append(f"{p['name']} (engagement d'un an, 45 semaines)")
        else:
            out.append(f"{p['name']} ({q} siège{'s' if q > 1 else ''})")
    return out


def order_total_ht(order: dict) -> float:
    return round(sum(PRODUCTS_BY_ID[i["product_id"]]["unit_price_ht"] * i["quantity"] for i in order["items"]), 2)


def plan_tickets(rng: random.Random, customers: list[dict], accounts: list[dict], orders: list[dict]) -> list[dict]:
    by_customer: dict[int, list[int]] = {}
    for i, o in enumerate(orders):
        by_customer.setdefault(o["customer_id"], []).append(i)
    n_annex = len(ANNEX_CUSTOMERS)
    tickets: list[dict] = []

    def add(cid, order_idx, sentiment, status, topic, scenario=None, arc=None, days_ago=None):
        if days_ago is None:
            if order_idx is not None:
                od = orders[order_idx]["days_ago"]
                days_ago = max(0.05, od - rng.uniform(0.5, min(60, max(1.0, od))))
            else:
                acc = accounts[cid - 1]
                days_ago = max(0.05, acc["created_days_ago"] - rng.uniform(0, min(90, acc["created_days_ago"])))
        tickets.append({
            "customer_id": cid, "order_idx": order_idx, "sentiment": sentiment, "status": status,
            "topic": topic, "scenario": scenario, "arc": arc, "days_ago": round(days_ago, 4),
        })

    # 1. Scénarios des comptes de démonstration
    for cid, spec in ANNEX_TICKETS.items():
        idxs = by_customer.get(cid, [])
        if isinstance(spec, dict):  # série d'escalade
            n = len(spec["tickets"])
            last_seq = spec["tickets"][-1][0]
            anchor = orders[idxs[last_seq]]["days_ago"] if last_seq is not None else 30
            start = max(sum(spec["gap_days"]) + 3, anchor - 5)
            cursor = start
            for k, ((seq, sent, st, brief), gap) in enumerate(zip(spec["tickets"], spec["gap_days"])):
                cursor -= gap
                order_idx = idxs[seq] if seq is not None else None
                # La première commande concernée doit précéder le premier ticket
                if order_idx is not None and orders[order_idx]["days_ago"] < cursor:
                    orders[order_idx]["days_ago"] = round(cursor + rng.uniform(5, 20), 4)
                add(cid, order_idx, sent, st, None, brief, arc={"position": k + 1, "total": n}, days_ago=max(0.2, cursor))
        else:
            for seq, sent, st, brief in spec:
                order_idx = idxs[seq] if seq is not None else None
                if st in ("Nouveau", "En cours", "En attente"):
                    days_ago = rng.uniform(0.2, 6)
                    if order_idx is not None and orders[order_idx]["days_ago"] < days_ago:
                        days_ago = max(0.1, orders[order_idx]["days_ago"] - 0.5)
                else:
                    days_ago = None
                add(cid, order_idx, sent, st, None, brief, days_ago=days_ago)

    # 2. Un ticket justificatif pour chaque commande annulée (hors démonstration, déjà couverte)
    for i, o in enumerate(orders):
        if o["status"] == "Annulée" and o["customer_id"] > n_annex:
            sent = _weighted(rng, ["Neutre", "Inquiet", "Mécontent", "Critique"], [35, 15, 35, 15])
            reasons = TOPICS["Annulation"]
            if sent in ("Mécontent", "Critique"):
                reasons = reasons[4:]
            add(o["customer_id"], i, sent, "Terminé", "annulation de la commande : " + rng.choice(reasons))

    # 3. Arcs d'escalade supplémentaires (13 clients ayant au moins 3 commandes)
    multi = [cid for cid, idxs in by_customer.items() if len(idxs) >= 3 and cid > n_annex]
    arc_customers = rng.sample(multi, 13)
    arc_outcomes = ["résolution"] * 5 + ["résiliation annoncée"] * 4 + ["toujours ouvert"] * 4
    rng.shuffle(arc_outcomes)
    for cid, outcome in zip(arc_customers, arc_outcomes):
        idxs = [i for i in by_customer[cid] if orders[i]["status"] != "Annulée"]
        order_idx = rng.choice(idxs)
        o = orders[order_idx]
        pids = [it["product_id"] for it in o["items"]]
        topic = rng.choice(TOPICS[_topic_category(pids)])
        n = rng.choice([3, 4, 4, 5])
        sentiments = {3: ["Inquiet", "Mécontent", "Critique"], 4: ["Neutre", "Inquiet", "Mécontent", "Critique"],
                      5: ["Neutre", "Inquiet", "Mécontent", "Mécontent", "Critique"]}[n]
        if outcome == "résolution":
            sentiments = sentiments[:-1] + ["Positif"]
        span = sum(rng.uniform(5, 14) for _ in range(n))
        cursor = rng.uniform(1, 4) + span if outcome == "toujours ouvert" else rng.uniform(span + 5, max(span + 10, o["days_ago"]))
        if o["days_ago"] < cursor:
            o["days_ago"] = round(cursor + rng.uniform(5, 25), 4)
        for k in range(n):
            last = k == n - 1
            status = "En cours" if (last and outcome == "toujours ouvert") else "Terminé"
            brief = (f"Ticket {k + 1} sur {n} d'une série qui se dégrade autour du même sujet ({topic}). "
                     f"Issue de la série : {outcome}.")
            add(cid, order_idx, sentiments[k], status, topic, brief, arc={"position": k + 1, "total": n}, days_ago=max(0.3, cursor))
            cursor -= rng.uniform(5, 14)

    # 4. Questions avant-vente des comptes sans commande
    for acc in accounts:
        if acc["order_count"] == 0:
            for _ in range(_weighted(rng, [1, 2], [88, 12])):
                sent = _weighted(rng, ["Positif", "Neutre", "Inquiet"], [20, 65, 15])
                add(acc["id"], None, sent, "Terminé", rng.choice(TOPICS["Avant-vente"]))

    # 5. Tickets courants jusqu'à atteindre le volume cible
    weighted_customers = [(a["id"], a["order_count"] ** 0.8) for a in accounts if a["order_count"] > 0 and a["id"] > n_annex]
    ids, w = zip(*weighted_customers)
    while len(tickets) < TARGET_TICKETS:
        cid = rng.choices(ids, weights=w, k=1)[0]
        idxs = by_customer[cid]
        if rng.random() < 0.85:
            order_idx = rng.choice(idxs)
            o = orders[order_idx]
            pids = [it["product_id"] for it in o["items"]]
            if o["status"] == "Annulée":
                continue
            topic = rng.choice(TOPICS[_topic_category([rng.choice(pids)])])
        else:
            order_idx = None
            topic = rng.choice(TOPICS["Général"])
        sent = _weighted(rng, ["Positif", "Neutre", "Inquiet", "Mécontent", "Critique"], [18, 46, 19, 13, 4])
        add(cid, order_idx, sent, "Terminé", topic)

    _assign_ticket_status(rng, tickets)

    # Séquence de messages, délais, interlocuteurs
    for k, t in enumerate(sorted(tickets, key=lambda t: -t["days_ago"]), start=1):
        t["ticket_key"] = f"T{k:04d}"
    tickets.sort(key=lambda t: t["ticket_key"])
    for t in tickets:
        senders = _senders(rng, t["status"])
        gaps = _gaps(rng, senders, t["sentiment"])
        total_days = sum(gaps) / 24
        if t["days_ago"] - total_days < 0.02:  # le fil doit se terminer avant la date du seed
            t["days_ago"] = round(total_days + rng.uniform(0.05, 0.6), 4)
        t["message_senders"] = senders
        t["gaps_hours"] = gaps
        t["hour"] = _business_hour(rng)
        t["support_agent"] = rng.choice(SUPPORT_TEAM)
        t["register"] = rng.choice(REGISTERS[t["sentiment"]])
        t["length"] = _weighted(rng, ["court", "moyen", "long"], [42, 40, 18])
    return tickets


def _assign_ticket_status(rng: random.Random, tickets: list[dict]) -> None:
    """~88 % terminés avec réponse, ~4 % terminés sans réponse, ~8 % ouverts (récents)."""
    n = len(tickets)
    fixed = [t for t in tickets if t["status"] != "Terminé" or t["scenario"]]
    free = [t for t in tickets if t not in fixed and not t["topic"].startswith("annulation")]
    n_open_target = round(n * 0.08) - sum(1 for t in fixed if t["status"] in ("Nouveau", "En cours", "En attente"))
    n_silent_target = round(n * 0.04) - sum(1 for t in fixed if t["status"] == "Terminé sans réponse")
    recent = sorted(free, key=lambda t: t["days_ago"])
    open_pool = recent[: int(n_open_target * 1.6)]
    opened = rng.sample(open_pool, n_open_target)
    for t in opened:
        t["status"] = _weighted(rng, ["Nouveau", "En cours", "En attente"], [38, 37, 25])
        t["days_ago"] = round(min(t["days_ago"], rng.uniform(0.1, 21)), 4)
    rest = [t for t in free if t not in opened and t["sentiment"] in ("Positif", "Neutre")]
    for t in rng.sample(rest, n_silent_target):
        t["status"] = "Terminé sans réponse"


# ---------------------------------------------------------------------------
def build_plan(customers: list[dict] | None = None) -> dict:
    customers = customers if customers is not None else load_customers()
    rng = random.Random(SEED)
    accounts, orders = plan_orders(rng, customers)
    tickets = plan_tickets(rng, customers, accounts, orders)
    # Cohérence chronologique : commande avant ses tickets, compte créé avant tout le reste
    for t in tickets:
        if t["order_idx"] is not None:
            o = orders[t["order_idx"]]
            if o["days_ago"] <= t["days_ago"]:
                o["days_ago"] = round(t["days_ago"] + rng.uniform(1, 6), 4)
    first_event = {}
    for o in orders:
        first_event[o["customer_id"]] = max(first_event.get(o["customer_id"], 0), o["days_ago"])
    for t in tickets:
        first_event[t["customer_id"]] = max(first_event.get(t["customer_id"], 0), t["days_ago"])
    for a in accounts:
        if a["created_days_ago"] <= first_event.get(a["id"], 0):
            a["created_days_ago"] = round(first_event[a["id"]] + rng.uniform(1, 10), 4)
    return {"customers": customers, "accounts": accounts, "orders": orders, "tickets": tickets}


def ticket_specs(plan: dict) -> list[dict]:
    """Fiches transmises au rédacteur (sous-agent ou API) pour écrire chaque fil de discussion."""
    customers, orders = plan["customers"], plan["orders"]
    specs = []
    for t in plan["tickets"]:
        c = customers[t["customer_id"] - 1]
        o = orders[t["order_idx"]] if t["order_idx"] is not None else None
        spec = {
            "ticket_key": t["ticket_key"],
            "client": {"entreprise": c["company_name"], "interlocuteur": c["contact_name"], "fonction": c["job_title"],
                       "secteur": c["sector"], "ville": c["city"]},
            "commande": None if o is None else {
                "reference": "{order_number}", "prestations": _order_label(o), "montant_ht": order_total_ht(o), "statut": o["status"],
            },
            "humeur": t["sentiment"],
            "statut_ticket": t["status"],
            "theme": t["topic"],
            "scenario": t["scenario"],
            "serie": t["arc"],
            "registre": t["register"],
            "longueur": t["length"],
            "conseiller_support": t["support_agent"],
            "message_senders": t["message_senders"],
            "delais": ["premier message"] + [_human_delay(g) for g in t["gaps_hours"][1:]],
        }
        specs.append(spec)
    return specs


if __name__ == "__main__":
    import collections
    plan = build_plan()
    o, t = plan["orders"], plan["tickets"]
    print("clients :", len(plan["customers"]), "| commandes :", len(o), "| tickets :", len(t),
          "| messages :", sum(len(x["message_senders"]) for x in t))
    print(collections.Counter(x["status"] for x in o))
    print(collections.Counter(x["status"] for x in t))
    print(collections.Counter(x["sentiment"] for x in t))
