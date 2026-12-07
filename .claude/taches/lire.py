# ETDEL © 2026 — lit le résultat d'une tâche lancée par lancer.sh : python .claude/taches/lire.py <nom> [longueur]
import json
import pathlib
import sys

nom = sys.argv[1]
longueur = int(sys.argv[2]) if len(sys.argv) > 2 else 3500
texte = (pathlib.Path(__file__).parent / "journal" / f"{nom}.json").read_text(encoding="utf-8", errors="replace")
try:
    d = json.loads(texte)
except ValueError:
    print("sortie brute :", texte[:1500])
    sys.exit(1)
refus = d.get("permission_denials") or []
print(f"{nom} : erreur {d.get('is_error')} | tours {d.get('num_turns')} | {d.get('duration_ms', 0) / 60000:.1f} min | "
      f"{d.get('total_cost_usd', 0):.2f} USD | refus de permission {len(refus)}")
for r in refus[:5]:
    print("  refus :", str(r)[:200])
print(str(d.get("result", ""))[:longueur])
