# ETDEL © 2026 — banque 3D : choix du modèle d'un objet S-57 d'après le catalogue, et son contrôle sur le maître d'essai
"""Modèle de la banque qui représente un objet du maître (docs/30_monde.md, § 7.9.4), d'après banque/catalogue.json
seul : choisir("BOYLAT", {"BOYSHP": 2, "CATLAM": 1, "COLOUR": "3"}) rend « bouee_laterale_babord_cylindrique ».

    python -m outils.monde_3d.banque_choisir     contrôle sur maitres/essai/maitre.gpkg
"""

import functools
import json
import numbers

from outils.chemins import BANQUE, MAITRES


@functools.cache
def catalogue() -> dict:
    return json.loads((BANQUE / "catalogue.json").read_text(encoding="utf-8"))


def _texte(valeur) -> str | None:
    """Valeur d'attribut S-57 sous une seule écriture : 2, 2.0 et « 2 » se valent, « 6, 2,6 » vaut « 6,2,6 » ;
    None pour un attribut nul (None, ou NaN dans une colonne numérique lue par pyogrio)."""
    if valeur is None or valeur != valeur:
        return None
    return str(int(valeur)) if isinstance(valeur, numbers.Real) else str(valeur).replace(" ", "")


def choisir(classe: str, attributs: dict) -> str:
    """Identifiant du modèle dont l'entrée au catalogue porte cette classe S-57 et dont chaque attribut représenté
    est celui de l'objet ; les autres attributs de l'objet ne comptent pas. LookupError si aucun modèle, ou
    plusieurs, ne le représentent : la banque ou le maître est à compléter, rien n'est choisi par défaut. Un
    remarquable n'est jamais choisi ainsi : c'est le maître qui le nomme (`x3d_modele`)."""
    trouves = [identifiant for identifiant, entree in catalogue().items()
               if entree["categorie"] != "remarquables" and entree.get("s57", {}).get("classe") == classe
               and all(_texte(attributs.get(a)) == _texte(v) for a, v in entree["s57"]["attributs"].items())]
    if len(trouves) != 1:
        decrit = ", ".join(f"{a}={v}" for a, v in attributs.items() if _texte(v) is not None)
        raise LookupError(f"{classe} ({decrit}) : {len(trouves)} modèles au catalogue {trouves}")
    return trouves[0]


def proche(classe: str, attributs: dict) -> str | None:
    """Pour un objet que la banque ne sait pas représenter (choisir lève LookupError) : le modèle de sa classe qui
    représente le plus de ses attributs, le premier dans l'ordre des identifiants à égalité ; None si la banque n'a
    aucun modèle de cette classe. L'appelant dit qu'il l'emploie : ce n'est pas le modèle de l'objet."""
    communs = {identifiant: sum(_texte(attributs.get(a)) == _texte(v) for a, v in entree["s57"]["attributs"].items())
               for identifiant, entree in sorted(catalogue().items())
               if entree["categorie"] != "remarquables" and entree.get("s57", {}).get("classe") == classe}
    return max(communs, key=communs.get, default=None)


# Objets du maître d'essai que la banque représente (outils/monde_s57/maitre_essai.py) : quatre latérales, la
# cardinale Ouest de la Roche du Nord et son voyant, les tourelles des deux musoirs.
ATTENDU = {
    "ESS-BOYLAT-0001": "bouee_laterale_tribord_conique", "ESS-BOYLAT-0002": "bouee_laterale_babord_cylindrique",
    "ESS-BOYLAT-0003": "bouee_laterale_tribord_conique", "ESS-BOYLAT-0004": "bouee_laterale_babord_cylindrique",
    "ESS-BOYCAR-0001": "bouee_cardinale_ouest", "ESS-TOPMAR-0001": "voyant_cardinal_ouest",
    "ESS-BCNLAT-0001": "tourelle_laterale_babord", "ESS-BCNLAT-0002": "tourelle_laterale_tribord",
}


def main() -> None:
    import pyogrio.raw   # ici seulement : choisir() ne demande que la bibliothèque standard

    from outils.monde_3d.generer import balise, couches

    classes = {entree["s57"]["classe"] for entree in catalogue().values() if entree["categorie"] != "remarquables"}
    choisis = {}
    for couche in couches(MAITRES / "essai" / "maitre.gpkg"):   # celles que le maître d'essai a
        if couche[:6] in classes and balise(couche[:6]):   # un duc-d'Albe (MORFAC) n'a de modèle que le coffre
            meta, _, _, valeurs = pyogrio.raw.read(MAITRES / "essai" / "maitre.gpkg", layer=couche,
                                                   read_geometry=False)
            for ligne in zip(*valeurs):
                objet = dict(zip(meta["fields"], ligne))
                choisis[objet["id_monde"]] = choisir(couche[:6], objet)
                print(f"  {objet['id_monde']} : {choisis[objet['id_monde']]}")
    assert choisis == ATTENDU, f"maître d'essai : {choisis}, attendu {ATTENDU}"
    print(f"  ok : les {len(choisis)} objets de balisage du maître d'essai ont leur modèle")


if __name__ == "__main__":
    main()
