# ETDEL © 2026 — gabarit du maître d'une zone : schéma du GeoPackage et création d'un maître à ce schéma
"""Source unique du schéma du maître (docs/30_monde.md, § 7.6) : tout outil qui lit ou écrit un maître le prend ici.

Un maître est un GeoPackage en Lambert Manche (§ 7.3.1) qui contient :
- une couche par classe S-57 et par primitive, `<CLASSE>_<P|L|A>` (point, ligne, surface), listées dans COUCHES ;
- la couche `plans_eau` : un polygone par plan d'eau à régime propre (§ 7.6.6) ;
- la table `ids`, sans géométrie : identifiant monde ↔ FIDN de la cellule S-57 (§ 7.3.7).

Champs d'une couche de classe, dans l'ordre :
- `id_monde` : `<zone>-<classe>-<numéro>` (§ 7.3.7), unique dans le maître ;
- les attributs S-57 de la classe sous leurs acronymes, tous ceux du catalogue (A, B et C, donc SORIND et SORDAT, la
  provenance du § 7.4.3), relevés dans les tables du catalogue OHI S-57 éd. 3.1 livrées avec GDAL (s57objectclasses.csv,
  s57attributes.csv) : énuméré (E) et entier (I) en entier, flottant (F) en réel, liste (L) en texte « 3,1 », le reste
  en texte ;
- les attributs 3D, ignorés à l'export S-57 (§ 7.6.2) : CHAMPS_3D ;
- `id_support` : `id_monde` de l'objet qui porte celui-ci (§ 7.6.3, § 7.8.3). Feu ou voyant : la bouée, la balise ou
  l'amer dont il est l'esclave dans la cellule ; marque fixe : l'ouvrage (musoir, quai, tourelle) sur lequel elle est
  posée, à moins de 20 m. Vide pour un objet qui n'est porté par rien ;
- `ecart` (oui/non) et `ecart_motif` : écart volontaire à la source, protégé à la réimportation (§ 7.11.4).
"""

import contextlib
import csv
import tomllib
from pathlib import Path

import numpy as np
import pyogrio
import pyogrio.raw
import pyproj
import shapely

from outils.chemins import CONFIG

# § 7.6.1, puis les classes ajoutées pour le maître d'essai (cardinale, balises des musoirs, voyant, bâti).
COUCHES = ("SLCONS_L", "SLCONS_A", "LNDARE_A", "COALNE_L", "DRGARE_A", "BOYLAT_P", "LIGHTS_P", "MORFAC_P", "BERTHS_P",
           "LNDMRK_P", "WRECKS_P", "UWTROC_P", "OBSTRN_P", "SBDARE_A", "TSSLPT_A",
           "BOYCAR_P", "BCNLAT_P", "TOPMAR_P", "BUISGL_A",
           # navigation d'une zone réelle (navigation.py) : marques spéciales, balise cardinale, brume, réflecteurs,
           # alignement et route recommandée, pontons flottants (§ 7.6.6)
           "BOYSPP_P", "BCNCAR_P", "BCNSPP_P", "FOGSIG_P", "RADRFL_P", "NAVLNE_L", "RECTRC_L", "PONTON_L",
           # terre d'une zone réelle (terre.py) : stations de signaux et station radar, équipements du mât ou de la
           # tour qui les porte (UOC, § 12.1.1) ; bâtiment remarquable et silo en point (UOC, § 4.8.15)
           "SISTAT_P", "RADSTA_P", "BUISGL_P", "SILTNK_P",
           # bâti d'une zone réelle (bati.py) : réservoirs en surface, à côté des bâtiments (BUISGL_A)
           "SILTNK_A",
           # port d'une zone réelle (terre.py) : grue (UOC, § 4.6.9.3), pont sur l'eau navigable (UOC, § 4.8.10)
           "CRANES_P", "BRIDGE_A",
           # balisage flottant de la base (base_balisage.py) : danger isolé, eaux saines, RACON, feu flottant et
           # bateau-feu ; en fin de liste, l'ordre des objets des cellules déjà écrites ne change pas
           "BOYISD_P", "BOYSAW_P", "RTPBCN_P", "LITFLT_P", "LITVES_P")
# Bâti en surface : celui de tout le rectangle d'une zone entre au maître, dans le patch et hors du patch (bati.py) ;
# seul celui de la zone à données est dans la cellule (exporteur.py).
BATI = ("BUISGL_A", "SILTNK_A")
PRIMITIVES = {"P": ("Point", "Point"), "L": ("Line", "LineString"), "A": ("Area", "Polygon")}  # nom S-57, type OGR
TYPES_S57 = {"E": "int32", "I": "int32", "F": "float64", "A": "object", "L": "object", "S": "object"}

CHAMPS_3D = {
    "x3d_hauteur": "float64",  # cote du dessus, m au-dessus du NM : couronnement de quai (§ 7.8.4), crête de digue,
                               # tête de duc-d'Albe, surface d'un terre-plein (§ 7.8.1, étape 3) ; égout d'un bâtiment,
                               # haut de ses murs (bati.py), son faîtage étant HEIGHT
    "x3d_defense": "object",   # type de défense le long de l'ouvrage : famille du catalogue de la banque (§ 7.9.4)
    "x3d_gabarit": "object",   # gabarit du bâti générique extrudé (§ 7.9.6) ; zone réelle : style « <murs>/<toit> »
                               # (vocabulaire : bati.py), une texture partagée par mot (§ 7.9.3)
    "x3d_modele": "object",    # modèle de la banque posé à la place de l'objet : identifiant du catalogue (§ 7.9.4)
    "x3d_cap": "float64",      # relèvement vrai, en degrés, vers lequel regarde la façade principale du modèle posé
                               # (§ 7.9.3 ; question ouverte 14) ; nul pour un objet de révolution
    "x3d_dans": "object",      # id_monde de l'objet dont le modèle représente déjà celui-ci (mât de signaux dans le
                               # modèle du feu d'un musoir) : rien n'est construit en 3D pour lui (§ 7.8.4)
}
CHAMPS_GESTION = {"id_support": "object", "ecart": "bool", "ecart_motif": "object"}


def _schema() -> dict[str, tuple[str | None, dict[str, str]]]:
    """{table: (type de géométrie OGR ou None, {champ: type numpy})}, dans l'ordre d'écriture."""
    donnees = Path(pyogrio.get_gdal_data_path())
    with open(donnees / "s57attributes.csv", newline="", encoding="latin-1") as fichier:
        types = {ligne["Acronym"]: ligne["Attributetype"] for ligne in csv.DictReader(fichier)}
    with open(donnees / "s57objectclasses.csv", newline="", encoding="latin-1") as fichier:
        classes = {ligne["Acronym"]: ligne for ligne in csv.DictReader(fichier)}
    schema = {}
    for couche in COUCHES:
        classe, (primitive, geometrie) = classes[couche[:6]], PRIMITIVES[couche[7]]
        if primitive not in classe["Primitives"]:
            raise ValueError(f"{couche} : primitive {primitive} hors catalogue S-57")
        attributs = (classe["Attribute_A"] + classe["Attribute_B"] + classe["Attribute_C"]).split(";")
        schema[couche] = (geometrie, {"id_monde": "object", **{a: TYPES_S57[types[a]] for a in attributs if a},
                                      **CHAMPS_3D, **CHAMPS_GESTION})
    # regime : « maree », « niveau_fixe » ou « ecluse » (§ 7.6.1) ; niveau : cote d'un plan d'eau à niveau fixe, m NM.
    schema["plans_eau"] = ("Polygon", {"id_monde": "object", "nom": "object", "regime": "object", "niveau": "float64",
                                       "SORIND": "object", "SORDAT": "object", "ecart": "bool",
                                       "ecart_motif": "object"})
    schema["ids"] = (None, {"id_monde": "object", "fidn": "int64"})   # FIDN : 1 à 2^32 − 2 (S-57, FOID)
    return schema


SCHEMA = _schema()

# Tables du relevé d'une carte marine recalée sur le monde (§ 7.4.2 : sous l'eau et sur l'estran la carte prime), écrites
# au maître d'une zone réelle par releve_carte.py. Hors des classes S-57 : ni id_monde, ni FIDN, ni export ; un maître
# neuf ne les porte pas. Profondeurs en m sous le zéro hydrographique de la carte ; SORIND, SORDAT : provenance (§ 7.4.3).
_SOURCE = {"SORIND": "object", "SORDAT": "object"}
RELEVE = {
    # tranche de profondeur d'après les teintes et l'isobathe 2 m ; borne nulle : estran (DRVAL1), plus de 10 m (DRVAL2)
    "carte_tranches": ("Polygon", {"DRVAL1": "float64", "DRVAL2": "float64", **_SOURCE}),
    "carte_isobathes": ("LineString", {"VALDCO": "float64", **_SOURCE}),   # limites entre deux tranches
    # étendue draguée à limites en tirets et sa mention ; id_monde : fond dragué du maître qui lui correspond ; tranche :
    # plan d'eau sans tirets ni lecture, coté par estime à la borne de sa tranche
    "carte_chenaux": ("Polygon", {"nom": "object", "id_monde": "object", "profondeur": "float64", "mention": "object",
                                  "tranche": "bool", **_SOURCE}),
    "carte_sondes": ("Point", {"sonde": "float64", **_SOURCE}),   # négative : découvrante
}


def scr() -> str:
    """Lambert Manche en WKT, d'après la définition PROJ de config/region_manche.toml (§ 7.3.1)."""
    projection = tomllib.loads((CONFIG / "region_manche.toml").read_text(encoding="utf-8"))["projection"]
    definition = pyproj.CRS(projection["proj"]).to_json_dict()
    definition["name"] = projection["nom"]
    return pyproj.CRS.from_json_dict(definition).to_wkt()


DATE_FICHIER = "2026-11-10T00:00:00.000Z"   # date écrite dans les GeoPackage (last_change), fixe : mêmes octets


@contextlib.contextmanager
def date_fixe():
    """Écritures de GeoPackage à date fixe ; l'option reprend sa valeur d'avant, même sur exception."""
    avant = pyogrio.get_gdal_config_option("OGR_CURRENT_DATE")
    pyogrio.set_gdal_config_options({"OGR_CURRENT_DATE": DATE_FICHIER})
    try:
        yield
    finally:
        pyogrio.set_gdal_config_options({"OGR_CURRENT_DATE": avant})


def creer(chemin: Path, objets: dict[str, list[dict]] | None = None) -> None:
    """Écrit à `chemin` un maître au schéma, vide ou rempli de `objets` : {table: [{"geometry": géométrie shapely,
    champ: valeur, …}]}. Un champ absent ou à None est nul ; un champ ou une table hors gabarit est refusé.
    Un fichier déjà là est remplacé."""
    objets = objets or {}
    if inconnues := set(objets) - set(SCHEMA):
        raise ValueError(f"tables hors gabarit : {sorted(inconnues)}")
    chemin.unlink(missing_ok=True)
    systeme = scr()
    for table, (geometrie, champs) in SCHEMA.items():
        lignes = objets.get(table, [])
        if inconnus := {champ for ligne in lignes for champ in ligne} - set(champs) - {"geometry"}:
            raise ValueError(f"{table} : champs hors gabarit {sorted(inconnus)}")
        valeurs = {champ: [ligne.get(champ) for ligne in lignes] for champ in champs}
        with date_fixe():
            pyogrio.raw.write(
                chemin,
                shapely.to_wkb(np.array([ligne["geometry"] for ligne in lignes], dtype=object)) if geometrie else None,
                # un nul est écrit par le masque ; le zéro du type ne fait que tenir sa place dans le tableau
                [np.array([np.zeros(1, type_)[0] if v is None else v for v in valeurs[champ]], dtype=type_)
                 for champ, type_ in champs.items()],
                list(champs),
                field_mask=[np.array([v is None for v in valeurs[champ]], dtype=bool) for champ in champs],
                layer=table, driver="GPKG", geometry_type=geometrie, crs=systeme if geometrie else None)
