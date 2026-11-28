"""Régénère le corpus textuel (clients et fils de tickets) avec un modèle léger via l'API Anthropic.

Le corpus livré dans `data/corpus/` a été produit avec exactement les mêmes consignes
(`tools/prompts/*.md`) par des sous-agents Claude Haiku. Ce script permet de le
reproduire ou de le faire varier ; il n'est PAS nécessaire pour utiliser le projet.

Prérequis :
    pip install -r requirements-generation.txt
    export ANTHROPIC_API_KEY=...         (ou une session `ant auth login`)

Usage :
    python3 tools/generate_data.py customers    # lots de 50 clients -> build/generation/customers/
    python3 tools/merge_customers.py            # -> data/corpus/customers.json
    python3 tools/export_ticket_batches.py      # fiches de tickets -> build/generation/tickets/specs_XX.json
    python3 tools/generate_data.py tickets      # fils de discussion -> build/generation/tickets/out_XX.json
    python3 tools/merge_tickets.py              # -> data/corpus/tickets_corpus.json
    python3 tools/seed.py                       # -> data/lutecia.db

Les lots déjà présents et valides sont conservés : relancer la commande reprend là où elle s'est arrêtée.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import anthropic

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generation_config import CUSTOMER_BATCHES, CUSTOMERS_PER_BATCH  # noqa: E402
from validate_batch import check_customers, check_tickets  # noqa: E402

MODEL = "claude-haiku-5-5"
ROOT = Path(__file__).resolve().parent.parent
PROMPTS = ROOT / "tools" / "prompts"
GEN = ROOT / "build" / "generation"
MAX_ATTEMPTS = 3

client = anthropic.Anthropic()


def ask(prompt: str) -> str:
    """Un appel au modèle ; renvoie le texte de la réponse."""
    with client.messages.stream(
        model=MODEL,
        max_tokens=48000,
        output_config={"effort": "low"},
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        message = stream.get_final_message()
    if message.stop_reason == "refusal":
        raise RuntimeError("le modèle a refusé la demande")
    if message.stop_reason == "max_tokens":
        raise RuntimeError("réponse tronquée (max_tokens atteint)")
    return "".join(b.text for b in message.content if b.type == "text")


def extract_json(text: str):
    """Récupère le JSON d'une réponse, éventuellement entouré d'un bloc ```json."""
    m = re.search(r"```(?:json)?\s*(.*?)```", text, flags=re.S)
    return json.loads(m.group(1) if m else text)


def generate_until_valid(prompt: str, out_path: Path, check) -> None:
    feedback = ""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            data = extract_json(ask(prompt + feedback))
        except (json.JSONDecodeError, RuntimeError) as e:
            feedback = f"\n\nTa réponse précédente était inutilisable ({e}). Renvoie uniquement le JSON demandé."
            continue
        out_path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        errors = check(out_path)
        if not errors:
            print(f"  {out_path.name} : OK")
            return
        print(f"  {out_path.name} : {len(errors)} erreur(s), tentative {attempt}/{MAX_ATTEMPTS}")
        feedback = ("\n\nTa réponse précédente contenait ces erreurs, corrige-les :\n- "
                    + "\n- ".join(errors[:30]))
    print(f"  {out_path.name} : échec après {MAX_ATTEMPTS} tentatives, à reprendre")


def customers() -> None:
    out_dir = GEN / "customers"
    out_dir.mkdir(parents=True, exist_ok=True)
    template = (PROMPTS / "customers.md").read_text(encoding="utf-8")
    for i, (theme, sectors, region, letters) in enumerate(CUSTOMER_BATCHES, 1):
        out = out_dir / f"batch_{i:02d}.json"
        if out.exists() and not check_customers(out, CUSTOMERS_PER_BATCH):
            continue
        print(f"Lot clients {i}/{len(CUSTOMER_BATCHES)} : {theme}")
        prompt = (template.replace("{theme}", theme)
                  .replace("{sectors}", ", ".join(f"« {s} »" for s in sectors))
                  .replace("{region}", region).replace("{letters}", letters)
                  .replace("{count}", str(CUSTOMERS_PER_BATCH)))
        prompt += "\n\nRéponds uniquement par le tableau JSON."
        generate_until_valid(prompt, out, lambda p: check_customers(p, CUSTOMERS_PER_BATCH))


def tickets() -> None:
    out_dir = GEN / "tickets"
    instructions = (PROMPTS / "tickets.md").read_text(encoding="utf-8")
    spec_files = sorted(out_dir.glob("specs_*.json"))
    if not spec_files:
        sys.exit("Aucune fiche : lancer d'abord tools/export_ticket_batches.py")
    for spec_file in spec_files:
        out = out_dir / spec_file.name.replace("specs_", "out_")
        if out.exists() and not check_tickets(out, spec_file):
            continue
        print(f"Lot tickets {spec_file.stem}")
        prompt = (instructions + "\n\n## Fiches à rédiger\n\n```json\n"
                  + spec_file.read_text(encoding="utf-8") + "\n```\n\nRéponds uniquement par l'objet JSON.")
        generate_until_valid(prompt, out, lambda p, s=spec_file: check_tickets(p, s))


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("customers", "tickets"):
        sys.exit(__doc__)
    {"customers": customers, "tickets": tickets}[sys.argv[1]]()
