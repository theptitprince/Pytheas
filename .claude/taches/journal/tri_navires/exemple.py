# ETDEL © 2026 — tri des navires : régénère exemples_protocole/navires_pas_variable.json (à lancer depuis Pytheas)
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, ".")
import pytheas
from pytheas.commun import protocole as pr
from pytheas.serveur.commandes import message_navires
from pytheas.serveur.scenario.exercice import charger_exercice
S = '[identite]\nnom = "essai"\nformat = 1\n[simulation]\nzone = "essai"\ngraine = 1\n[[navires]]\nnom = "propre"\nmodele = "ferry_cote_d_opale"\njoue = true\nlat = 45.9459783\nlon = -6.0967260\ncap_vrai_deg = 0.0\nvitesse_noeuds = 5.0\nregime = "autopropulsion"\n'
with tempfile.TemporaryDirectory() as t:
    f = Path(t) / "s.toml"; f.write_text(S, encoding="utf-8")
    m = message_navires(charger_exercice(f, apercu=True))
def douze(v):
    if isinstance(v, bool) or isinstance(v, int) or v is None or isinstance(v, str): return v
    if isinstance(v, float): return float(f"{v:.12g}")
    if isinstance(v, dict): return {k: douze(x) for k, x in v.items()}
    return [douze(x) for x in v]
p = Path("pytheas/commun/exemples_protocole/navires_pas_variable.json")
d = json.loads(p.read_text(encoding="utf-8"))
d["trame"] = json.dumps(douze(m), ensure_ascii=False, separators=(",", ":"))
d["lu"] = json.loads(json.dumps(pr.lire_message(d["trame"]), sort_keys=True))
suffixe = " ; régénérée en 0.29.0 (Côte d'Opale à la place du navire de la classe E-Flexer retiré)"
if suffixe not in d["description"]: d["description"] += suffixe
p.write_text(json.dumps(d, ensure_ascii=False, indent=2, sort_keys=False) + "\n", encoding="utf-8", newline="\n")
