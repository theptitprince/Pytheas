# ETDEL © 2026 — mer d'un monde en pyramide : masque terre-mer et cote des fonds au pas de 25 m, par pièces (affichage)
"""Mer d'un monde en pyramide (0.29.0, voie B décidée par ETDEL le 23/11/2026) : dérivée des fonds que lit le serveur
(`BathymetrieNiveaux`, mêmes grilles, même règle « à terre » : cote < `cote_terre`, soit altitude au-dessus de la PM95),
produite au chargement de la zone dans `carte/mer/` du dossier du monde (comme les rendus S-57, `carte/` n'est pas
copié par `construire.ps1`), refaite seulement quand la version du monde (`monde.json`) ou FORMAT_MER change. Les postes
en tirent l'abri des vagues (fetch) et la teinte des fonds ; le serveur n'en lit rien (ni physique, ni radar).

Pièces carrées de CELLULES × CELLULES mailles de PAS m, sur un réseau fixe du Lambert Manche (coin sud-ouest multiple de
TAILLE) ; une pièce sans aucune donnée n'est pas écrite. Une maille : `uint8`, 0 terre, 255 hors du monde, sinon eau,
code = 1 + arrondi((cote − cote_origine) / PAS_COTE), borné à 254 (cote moyenne au ZH, m, positive vers le bas, des
échantillons en eau). Échantillons : au pas de PAS / SOUS (5 m) dans une pièce que touche un niveau plus fin que PAS
(15 et 13), au centre de la maille ailleurs ; chacun prend la maille du niveau le plus fin qui en a une (plus proche,
sans interpolation). Terre par maximum : une maille est terre si un échantillon y est terre (digues et jetées de 10 à
20 m restent des terres). Fichier d'une pièce : les CELLULES² octets, lignes du Sud vers le Nord, compressés par zlib
(niveau 9, déterministe). En-tête commun et liste des pièces : `carte/mer/index.json`."""

from __future__ import annotations

import hashlib
import json
import math
import os
import zlib
from pathlib import Path

import numpy as np

from pytheas.commun.bathymetrie import BITS_BLOC

FORMAT_MER = 1                 # à augmenter à tout changement du calcul : le cache d'avant est alors refait
DOSSIER_MER = "carte/mer"
INDEX_MER = f"{DOSSIER_MER}/index.json"
PAS = 25.0                     # m (consigne de la tâche abri_mer : pas de 25 m)
CELLULES = 512                 # mailles par côté d'une pièce : 12,8 km
TAILLE = PAS * CELLULES
SOUS = 5                       # échantillons par côté de maille là où un niveau de 5 ou 10 m existe
PAS_COTE = 0.5                 # m ; ESTIME (choix de conception) : assez pour la teinte des fonds
TERRE, HORS_MONDE = 0, 255


def _rangs(m, debut: float, fin: float, axe: int) -> tuple[int, int]:
    """Indices [i0, i1) des mailles du niveau `m` sur l'axe (0 : lignes, n ; 1 : colonnes, e) qui touchent [debut, fin)."""
    origine = (m.n0 if axe == 0 else m.e0) - 0.5 * m.pas
    nombre = m.grille.shape[axe]
    return (max(0, math.floor((debut - origine) / m.pas)), min(nombre, math.ceil((fin - origine) / m.pas)))


def _touche(m, x0: float, y0: float) -> bool:
    """Vrai si un bloc rempli du niveau `m` recoupe la pièce de coin (x0, y0)."""
    (i0, i1), (j0, j1) = _rangs(m, y0, y0 + TAILLE, 0), _rangs(m, x0, x0 + TAILLE, 1)
    if i0 >= i1 or j0 >= j1:
        return False
    b = BITS_BLOC
    return bool(m.grille.table[i0 >> b:((i1 - 1) >> b) + 1, j0 >> b:((j1 - 1) >> b) + 1].any())


def _piece(fonds, x0: float, y0: float, origine: float) -> np.ndarray | None:
    """Codes (CELLULES, CELLULES) d'une pièce, lignes du Sud vers le Nord ; None sans aucune donnée."""
    sous = SOUS if any(m.pas < PAS and _touche(m, x0, y0) for m in fonds.niveaux) else 1
    k = CELLULES * sous
    t = (np.arange(k) + 0.5) * (PAS / sous)
    n, e = y0 + t, x0 + t
    valeurs = np.full((k, k), np.nan, dtype=np.float32)
    for m in fonds.niveaux:                                   # du plus fin au plus grossier : le plus fin l'emporte
        i = np.floor((n - m.n0) / m.pas + 0.5).astype(np.int64)
        j = np.floor((e - m.e0) / m.pas + 0.5).astype(np.int64)
        lignes = np.nonzero((i >= 0) & (i < m.grille.shape[0]))[0]
        colonnes = np.nonzero((j >= 0) & (j < m.grille.shape[1]))[0]
        if lignes.size == 0 or colonnes.size == 0:
            continue
        r0, r1, c0, c1 = lignes[0], lignes[-1] + 1, colonnes[0], colonnes[-1] + 1
        ici = valeurs[r0:r1, c0:c1]
        manque = np.isnan(ici)
        if manque.any():
            ici[manque] = m.grille[i[r0:r1, None], j[None, c0:c1]][manque]
    if np.isnan(valeurs).all():
        return None
    valeurs = valeurs.reshape(CELLULES, sous, CELLULES, sous)
    terre = (valeurs < fonds.cote_terre).any(axis=(1, 3))
    eau = ~np.isnan(valeurs) & ~(valeurs < fonds.cote_terre)
    nombre = eau.sum(axis=(1, 3))
    somme = np.where(eau, valeurs, 0.0).sum(axis=(1, 3), dtype=np.float64)
    codes = np.full((CELLULES, CELLULES), HORS_MONDE, dtype=np.uint8)
    mouille = nombre > 0
    codes[mouille] = 1 + np.clip(np.rint((somme[mouille] / nombre[mouille] - origine) / PAS_COTE), 0, 253)
    codes[terre] = TERRE
    return codes


def _ecrire(chemin: Path, octets: bytes) -> None:
    temporaire = chemin.with_name(f"{chemin.name}.{os.getpid()}.tmp")
    temporaire.write_bytes(octets)
    os.replace(temporaire, chemin)


def _entree(chemin: str, octets: bytes) -> dict:
    return {"chemin": chemin, "taille": len(octets), "sha256": hashlib.sha256(octets).hexdigest()}


def mer_monde(dossier: Path, fonds, version: str) -> tuple[dict, dict[str, dict]]:
    """(index, pièces) de la mer du monde de `dossier` : {chemin, taille, sha256} de `carte/mer/index.json` et
    {chemin: {chemin, taille, sha256}} des pièces ; produites depuis `fonds` (`BathymetrieNiveaux`) si le cache manque,
    est incomplet, ou porte une autre version du monde ou un autre FORMAT_MER."""
    dossier = Path(dossier)
    fichier_index = dossier / INDEX_MER
    try:
        octets = fichier_index.read_bytes()
        index = json.loads(octets)
        if (version and index.get("format") == FORMAT_MER and index.get("monde") == version
                and all(p["chemin"].startswith(f"{DOSSIER_MER}/") and ".." not in p["chemin"].split("/")
                        and (dossier / p["chemin"]).stat().st_size == p["taille"] for p in index["pieces"])):
            return _entree(INDEX_MER, octets), {p["chemin"]: {c: p[c] for c in ("chemin", "taille", "sha256")}
                                                 for p in index["pieces"]}
    except (OSError, ValueError, KeyError, TypeError):
        pass
    (dossier / DOSSIER_MER).mkdir(parents=True, exist_ok=True)
    fichier_index.unlink(missing_ok=True)            # un index n'annonce jamais des pièces en cours de réécriture
    origine = math.floor(fonds.cote_terre / PAS_COTE) * PAS_COTE   # estran compris (cotes négatives jusqu'à la PM95)
    bas = [(m.e0 - 0.5 * m.pas, m.n0 - 0.5 * m.pas) for m in fonds.niveaux]
    hauts = [(m.e0 + (m.grille.shape[1] - 0.5) * m.pas, m.n0 + (m.grille.shape[0] - 0.5) * m.pas) for m in fonds.niveaux]
    pieces = []
    for ligne in range(math.floor(min(b[1] for b in bas) / TAILLE), math.ceil(max(h[1] for h in hauts) / TAILLE)):
        for colonne in range(math.floor(min(b[0] for b in bas) / TAILLE), math.ceil(max(h[0] for h in hauts) / TAILLE)):
            x0, y0 = colonne * TAILLE, ligne * TAILLE
            codes = _piece(fonds, x0, y0, origine)
            if codes is None:
                continue
            chemin = f"{DOSSIER_MER}/{colonne}_{ligne}.bin"
            octets = zlib.compress(codes.tobytes(), 9)
            _ecrire(dossier / chemin, octets)
            pieces.append({"x": x0, "y": y0, **_entree(chemin, octets)})
    gardees = {p["chemin"] for p in pieces}
    for ancienne in (dossier / DOSSIER_MER).glob("*.bin"):
        if f"{DOSSIER_MER}/{ancienne.name}" not in gardees:
            ancienne.unlink()
    index = {"format": FORMAT_MER, "monde": version, "pas_m": PAS, "cellules": CELLULES, "taille_m": TAILLE,
             "type": "uint8", "compression": "zlib", "ordre_lignes": "sud_vers_nord",
             "codes": {"terre": TERRE, "hors_monde": HORS_MONDE, "eau_min": 1, "eau_max": 254},
             "cote_origine": origine, "pas_cote": PAS_COTE, "reference": "zero hydrographique", "pieces": pieces}
    octets = json.dumps(index, indent=1, sort_keys=True).encode("utf-8")
    _ecrire(fichier_index, octets)
    return _entree(INDEX_MER, octets), {p["chemin"]: {c: p[c] for c in ("chemin", "taille", "sha256")} for p in pieces}
