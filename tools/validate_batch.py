"""Vérifie un fichier de lot produit par le générateur (clients ou tickets).

Usage :
    python3 tools/validate_batch.py customers <fichier.json> [nombre_attendu]
    python3 tools/validate_batch.py tickets <fichier.json> <fichier_specs.json>
Code retour 0 si le lot est valide, 1 sinon (les erreurs sont listées).
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generation_config import SECTORS  # noqa: E402

EMAIL_RE = re.compile(r"^[a-z0-9._-]+@[a-z0-9.-]+\.[a-z]{2,10}$")
FORBIDDEN_SURNAMES = {"dupont", "durand", "martin", "bernard", "petit", "dubois", "leroy", "moreau", "simon", "laurent"}
FREEMAIL = ("gmail.", "outlook.", "hotmail.", "yahoo.", "orange.fr", "free.fr", "wanadoo.")
AI_TELLS = ["—", "N'hésitez pas à revenir vers nous", "En tant que", "Je reste à votre entière disposition pour toute",
            "Cordialement,\n\nCordialement"]


def check_customers(path, expected):
    errors = []
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, list):
        return ["la racine doit être un tableau JSON"]
    if expected and len(data) != expected:
        errors.append(f"{len(data)} fiches au lieu de {expected}")
    seen = {"company_name": set(), "email": set(), "surname": set()}
    for i, c in enumerate(data):
        for f in ("company_name", "contact_name", "job_title", "email", "sector", "city"):
            if not isinstance(c.get(f), str) or not c[f].strip():
                errors.append(f"fiche {i}: champ {f} manquant")
        if errors:
            continue
        if c["sector"] not in SECTORS:
            errors.append(f"fiche {i}: secteur inconnu « {c['sector']} »")
        if not EMAIL_RE.match(c["email"]) or c["email"].endswith(FREEMAIL) or any(f in c["email"] for f in FREEMAIL):
            errors.append(f"fiche {i}: e-mail invalide « {c['email']} »")
        surname = c["contact_name"].split()[-1].lower()
        if surname in FORBIDDEN_SURNAMES:
            errors.append(f"fiche {i}: nom de famille interdit « {surname} »")
        if re.search(r"\d", c["company_name"] + c["contact_name"]):
            errors.append(f"fiche {i}: chiffre dans un nom")
        for key, val in (("company_name", c["company_name"].lower()), ("email", c["email"]), ("surname", surname)):
            if val in seen[key]:
                errors.append(f"fiche {i}: doublon {key} « {val} »")
            seen[key].add(val)
    return errors


def check_tickets(path, specs_path):
    errors = []
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    specs = json.loads(Path(specs_path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return ["la racine doit être un objet JSON {clé_ticket: {...}}"]
    for spec in specs:
        key = spec["ticket_key"]
        t = data.get(key)
        if t is None:
            errors.append(f"{key}: absent")
            continue
        if not isinstance(t.get("subject"), str) or not t["subject"].strip():
            errors.append(f"{key}: sujet manquant")
        msgs = t.get("messages")
        if not isinstance(msgs, list):
            errors.append(f"{key}: messages manquants")
            continue
        senders = [m.get("sender") for m in msgs]
        if senders != spec["message_senders"]:
            errors.append(f"{key}: séquence {senders} au lieu de {spec['message_senders']}")
        for j, m in enumerate(msgs):
            content = m.get("content")
            if not isinstance(content, str) or len(content.strip()) < 15:
                errors.append(f"{key}: message {j} vide ou trop court")
                continue
            for tell in AI_TELLS:
                if tell in content:
                    errors.append(f"{key}: message {j} contient « {tell} » (à reformuler)")
            if re.search(r"CMD-\d{4}", content):
                errors.append(f"{key}: message {j} écrit un numéro de commande en dur (utiliser {{order_number}})")
            if re.search(r"\b\d{1,2}/\d{1,2}(/\d{2,4})?\b|\b20\d{2}\b", content):
                errors.append(f"{key}: message {j} contient une date absolue")
    extra = set(data) - {s["ticket_key"] for s in specs}
    if extra:
        errors.append(f"clés inattendues : {sorted(extra)[:5]}")
    return errors


if __name__ == "__main__":
    kind, path = sys.argv[1], sys.argv[2]
    if kind == "customers":
        errs = check_customers(path, int(sys.argv[3]) if len(sys.argv) > 3 else None)
    else:
        errs = check_tickets(path, sys.argv[3])
    if errs:
        print(f"{len(errs)} erreur(s) :")
        print("\n".join(" - " + e for e in errs[:60]))
        sys.exit(1)
    print("OK")
