"""Découpe les fiches de tickets en lots pour le rédacteur (sous-agents ou API).

Les tickets d'un même client restent dans le même lot (séries d'escalade cohérentes).
Usage : python3 tools/export_ticket_batches.py [taille_lot]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plan import build_plan, ticket_specs  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build" / "generation" / "tickets"


def batches(specs: list[dict], size: int) -> list[list[dict]]:
    by_client: dict[str, list[dict]] = {}
    for s in specs:
        by_client.setdefault(s["client"]["entreprise"], []).append(s)
    groups = sorted(by_client.values(), key=lambda g: g[0]["ticket_key"])
    out, cur = [], []
    for g in groups:
        if cur and len(cur) + len(g) > size:
            out.append(cur)
            cur = []
        cur.extend(g)
    if cur:
        out.append(cur)
    return out


if __name__ == "__main__":
    size = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    OUT.mkdir(parents=True, exist_ok=True)
    specs = ticket_specs(build_plan())
    bs = batches(specs, size)
    for i, b in enumerate(bs, 1):
        (OUT / f"specs_{i:02d}.json").write_text(json.dumps(b, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(specs)} fiches en {len(bs)} lots")
