# ETDEL © 2026 — test du contrôle plans_eau.json lu par le serveur (PYTHONPATH=.;<dossier de Pytheas> python -m outils.monde_recette.test_plans_eau)
import json, shutil, tempfile
from pathlib import Path

from outils.monde_recette.recette import plans_eau_lus

SOURCE = Path("maree")   # marée et plans d'eau du dépôt, ceux que le monde livre (§ 7.12.1)


def essai(modifier):
    """Résultat du contrôle sur un monde livré dont plans_eau.json est celui du dépôt, modifié par `modifier(doc)` ou
    remplacé par du texte."""
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "maree").mkdir()
        for n in ("VE", "ME"):
            for e in ("json", "f32"):
                shutil.copyfile(SOURCE / f"{n}.{e}", Path(t) / "maree" / f"{n}.{e}")
        doc = json.loads((SOURCE / "plans_eau.json").read_text(encoding="utf-8"))
        r = modifier(doc)
        (Path(t) / "plans_eau.json").write_text(r if isinstance(r, str) else json.dumps(doc), encoding="utf-8")
        return plans_eau_lus(Path(t))


def test():
    assert not essai(lambda d: None)[1], essai(lambda d: None)   # mats de deux nombres : passe
    assert essai(lambda d: d["portes"][0].update(mats=[["a", "b"]]))[1]   # nombre illisible : échoue
    assert essai(lambda d: d["portes"][0].pop("segment"))[1]   # porte incomplète : échoue
    assert essai(lambda d: '{"format": 1, "plans": [')[1]   # fichier corrompu : échoue
    trois = essai(lambda d: d["portes"][0].update(mats=[m + [2.0] for m in d["portes"][0]["mats"]]))[1]
    print("mats à trois nombres :", "échoue (lecteur actuel de Pytheas, attendu)" if trois else "passe (lecteur corrigé)")


test(); print("ok")
