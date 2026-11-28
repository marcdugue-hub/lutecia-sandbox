"""Fusionne les lots de clients générés, déduplique et produit data/corpus/customers.json.

Les 20 comptes de démonstration (annex.py) sont placés en tête, puis les clients générés.
"""
import collections
import glob
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from annex import ANNEX_CUSTOMERS  # noqa: E402
from plan import ORDER_DISTRIBUTION, PROSPECTS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ("company_name", "contact_name", "job_title", "email", "sector", "city")
MAX_SAME_SURNAME = 6


def main(batch_dir: str = "build/generation/customers") -> None:
    needed = sum(ORDER_DISTRIBUTION.values()) - len(ANNEX_CUSTOMERS) + PROSPECTS
    annex = [{k: a[k] for k in FIELDS} for a in ANNEX_CUSTOMERS]
    seen_company = {a["company_name"].lower() for a in annex}
    seen_email = {a["email"] for a in annex}
    seen_contact = {a["contact_name"].lower() for a in annex}
    surnames = collections.Counter(a["contact_name"].split()[-1].lower() for a in annex)
    kept, dropped = [], 0
    for f in sorted(glob.glob(str(ROOT / batch_dir / "batch_*.json"))):
        for c in json.loads(Path(f).read_text(encoding="utf-8")):
            c = {k: c[k].strip() for k in FIELDS}
            sur = c["contact_name"].split()[-1].lower()
            if (c["company_name"].lower() in seen_company or c["email"] in seen_email
                    or c["contact_name"].lower() in seen_contact or surnames[sur] >= MAX_SAME_SURNAME):
                dropped += 1
                continue
            seen_company.add(c["company_name"].lower())
            seen_email.add(c["email"])
            seen_contact.add(c["contact_name"].lower())
            surnames[sur] += 1
            kept.append(c)
    print(f"{len(kept)} clients uniques retenus ({dropped} écartés), {needed} nécessaires")
    if len(kept) < needed:
        sys.exit("Pas assez de clients : générer un lot supplémentaire.")
    rng = random.Random(1214)
    rng.shuffle(kept)  # mélange des secteurs dans l'ordre des identifiants
    out = annex + kept[:needed]
    path = ROOT / "data" / "corpus" / "customers.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(out)} clients écrits dans {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
