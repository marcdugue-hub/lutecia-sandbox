"""Fusionne les lots de fils de discussion rédigés en un seul corpus : data/corpus/tickets_corpus.json.

Chaque lot est revalidé contre ses fiches. Un contrôle d'ensemble signale les
phrases d'ouverture ou de clôture trop souvent répétées (signe de texte artificiel).
"""
import collections
import glob
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_batch import check_tickets  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
GEN = ROOT / "build" / "generation" / "tickets"
OUT = ROOT / "data" / "corpus" / "tickets_corpus.json"


def first_sentence(text: str) -> str:
    body = re.sub(r"^(bonjour|hello|madame|monsieur|cher|chère)[^\n,]*[,\n]\s*", "", text.strip(), flags=re.I)
    return re.split(r"(?<=[.!?])\s", body, maxsplit=1)[0][:80].lower()


def main(allow_partial: bool = False) -> None:
    corpus, problems = {}, 0
    specs_files = sorted(GEN.glob("specs_*.json"))
    for spec_file in specs_files:
        out_file = GEN / spec_file.name.replace("specs_", "out_")
        if not out_file.exists():
            print(f"manquant : {out_file.name}")
            problems += 1
            continue
        errs = check_tickets(out_file, spec_file)
        if errs:
            print(f"{out_file.name} : {len(errs)} erreur(s), ex. {errs[0]}")
            problems += 1
            continue
        corpus.update(json.loads(out_file.read_text(encoding="utf-8")))
    if problems and not allow_partial:
        sys.exit(f"{problems} lot(s) à reprendre avant fusion.")
    openings = collections.Counter(first_sentence(m["content"]) for t in corpus.values() for m in t["messages"])
    repeated = [(s, n) for s, n in openings.most_common(10) if n >= 6]
    if repeated:
        print("Ouvertures fréquentes (à surveiller) :")
        for s, n in repeated:
            print(f"  {n:>3} × {s}")
    OUT.write_text(json.dumps(dict(sorted(corpus.items())), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    n_msg = sum(len(t["messages"]) for t in corpus.values())
    print(f"{len(corpus)} tickets / {n_msg} messages écrits dans {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main("--partial" in sys.argv)
