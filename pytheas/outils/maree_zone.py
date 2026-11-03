# ETDEL © 2026 — atelier de zones (J12) : partie « marée » du paquet (constantes, validation, atlas de courants)
"""Partie « marée » du paquet d'une zone : `construire_partie_maree(nom_zone, section_maree, dossier_paquet)`.

Pour chaque port de `[[maree.ports]]` de zone.toml : lecture des observations téléchargées (`maree_donnees`), analyse
harmonique sur la période d'analyse, validation sur la période de validation (`maree_analyse`). Écrit dans
`dossier_paquet / "maree"` :

- `constantes.json` : constantes de tous les ports (champs de `ConstantesPort`, phases en degrés), niveau moyen en
  IGN69, rôle du port, statistiques d'analyse et de validation, port du coefficient ;
- `rapport_maree.txt` : rapport lisible (sources, constituants, validation chiffrée, limites) ;
- `champ_atlas.npz` si `[[maree.atlas]]` est déclaré : courants des atlas 2D du SHOM rééchantillonnés sur une grille
  régulière du plan de calcul de la zone (format en tête de `ecrire_champ_atlas`).

Aucun champ harmonique de courant (constantes u, v par constituant) n'existe en données ouvertes sans compte pour ces
zones (recherche J12, note de l'agent marée) : l'atlas horaire du SHOM est la seule source ; `champ.npz` harmonique
n'est donc pas écrit.

Format de la section (proposé pour zone.toml) :

    [maree]
    hauteur_m = 4.03                 # marée fixe (secours, inchangée)
    reference = "ZH"
    modele = "harmonique"
    port_reference = "Calais"        # port dont le ZH est le ZH de référence de la zone ([verticale] site)
    coefficient = { port = "Brest", marnage_ve = 5.90, marnage_me = 2.80, source = "…" }
    champ = { pas = 250.0, pas_minutes = 30 }
    [[maree.ports]]
    nom = "Calais"
    lat = 50.9693985
    lon = 1.86772001
    zh_ign69 = -3.459
    role = "hauteurs"                # « hauteurs » (marée de la zone), « reference_atlas », « coefficient »
    source = "shom_refmar"           # dossier de donnees/telechargements
    format = "refmar"                # « refmar » ou « bodc »
    station = "calais"
    sources_refmar = [4]             # analyse : validées horaires
    analyse = ["2022-12-29", "2024-01-01"]
    validation = ["2024-01-01", "2025-01-01"]
    sources_validation = [3]         # validation : validées 10 min (« bodc » : sans objet)
    [[maree.atlas]]                  # par priorité décroissante (le plus fin d'abord)
    source = "shom_atlas_courants_2d"
    fichier = "extrait/…/ATLASDYN-SURF_TELEMAC3D-SURF_R1121200_CALAIS-557-250M-5min.nc"
    port_reference = "Calais"
    etale = "PM"
"""

from __future__ import annotations

import datetime as dt
import json
import math
from pathlib import Path

import numpy as np

from pytheas.commun.bibliotheque import lire_zone
from pytheas.commun.geo import PlanCalcul
from pytheas.commun.maree import ConstantesPort
from pytheas.outils import maree_analyse as ma
from pytheas.outils import maree_donnees as md

RACINE = Path(__file__).resolve().parents[2]
DOSSIER_TELECHARGEMENTS = RACINE / "donnees" / "telechargements"
ROLES = ("hauteurs", "reference_atlas", "coefficient")
FORMAT_CONSTANTES = 1
PAS_CHAMP_DEFAUT = 250.0       # m : pas des atlas fins du SHOM (250 m)
PAS_MINUTES_DEFAUT = 30        # min : échéances retenues (l'atlas est au pas de 5 min ; ESTIME, mémoire bornée)


class ErreurMareeZone(ValueError):
    pass


def _periode(port: dict, cle: str) -> tuple[str, str] | None:
    p = port.get(cle)
    if p is None:
        return None
    if not (isinstance(p, (list, tuple)) and len(p) == 2):
        raise ErreurMareeZone(f"[[maree.ports]] {port.get('nom')} : {cle} = [début, fin] attendu")
    return str(p[0]), str(p[1])


def _verifier_port(port: dict) -> None:
    for cle in ("nom", "lat", "lon", "source", "station", "analyse"):
        if cle not in port:
            raise ErreurMareeZone(f"[[maree.ports]] : clé « {cle} » manquante ({port.get('nom', '?')})")
    if port.get("role", "hauteurs") not in ROLES:
        raise ErreurMareeZone(f"[[maree.ports]] {port['nom']} : rôle inconnu {port.get('role')!r}")


def analyser_port(port: dict, dossier_telechargements: Path = DOSSIER_TELECHARGEMENTS
                  ) -> tuple[ma.ResultatAnalyse, ma.Validation | None, dict]:
    """Analyse et validation d'un port déclaré dans [[maree.ports]]."""
    _verifier_port(port)
    debut, fin = _periode(port, "analyse")
    t, h = md.lire_observations(dossier_telechargements, port, debut, fin)
    if t.size == 0:
        raise ErreurMareeZone(f"{port['nom']} : aucune observation entre {debut} et {fin}")
    zh = port.get("zh_ign69")
    source_obs = (f"{port['source']}/{port['station']} ({port.get('format', 'refmar')}"
                  + (f", sources {list(port.get('sources_refmar', [4]))}" if port.get("format", "refmar") == "refmar"
                     else "") + f"), analyse du {debut} au {fin}")
    res = ma.analyser(t, h, str(port["nom"]), float(port["lat"]), float(port["lon"]),
                      None if zh is None else float(zh), source=source_obs)
    val = None
    periode = _periode(port, "validation")
    info = {"analyse": [debut, fin], "validation": list(periode) if periode else None}
    if periode:
        pv = dict(port)
        if port.get("format", "refmar") == "refmar":
            pv["sources_refmar"] = list(port.get("sources_validation", port.get("sources_refmar", [4])))
        tv, hv = md.lire_observations(dossier_telechargements, pv, *periode)
        if tv.size:
            val = ma.valider(res.constantes, tv, hv)
    return res, val, info


def construire_partie_maree(nom_zone: str, section_maree: dict, dossier_paquet: Path,
                            dossier_telechargements: Path = DOSSIER_TELECHARGEMENTS, journal=print) -> dict:
    """Construit la partie marée du paquet de la zone ; rend un résumé (chemins écrits, ports, avertissements)."""
    ports = section_maree.get("ports", [])
    if not ports:
        raise ErreurMareeZone("[maree] : aucun port déclaré ([[maree.ports]])")
    sortie = Path(dossier_paquet) / "maree"
    sortie.mkdir(parents=True, exist_ok=True)
    noms = [p.get("nom") for p in ports]
    if len(set(noms)) != len(noms):
        raise ErreurMareeZone("[[maree.ports]] : noms en double")
    port_reference = section_maree.get("port_reference")
    if port_reference is not None and port_reference not in noms:
        raise ErreurMareeZone(f"[maree] port_reference {port_reference!r} absent de [[maree.ports]]")

    rapport = [f"Marée de la zone {nom_zone} — atelier de zones (J12), construit le "
               f"{dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M')} UTC", ""]
    entrees = []
    constantes: dict[str, ConstantesPort] = {}
    avertissements: list[str] = []
    for port in ports:
        journal(f"  marée : {port['nom']}")
        res, val, info = analyser_port(port, dossier_telechargements)
        c = res.constantes
        constantes[c.nom] = c
        d = c.vers_dict()
        d["role"] = port.get("role", "hauteurs")
        d["z0_ign69"] = None if c.zh_ign69 is None else c.z0 + c.zh_ign69
        d["analyse"] = {"debut": md.date_texte(res.debut), "fin": md.date_texte(res.fin),
                        "n_observations": res.n_observations, "duree_jours": res.duree_jours,
                        "pas_median_s": res.pas_median_s, "ecartes_rayleigh": list(res.ecartes_rayleigh),
                        "ecartes_nyquist": list(res.ecartes_nyquist)}
        d["validation"] = None if val is None else val.vers_dict()
        if "source_zh" in port:
            d["source_zh"] = str(port["source_zh"])
        entrees.append(d)
        rapport.append(ma.texte_analyse(res))
        if val is not None:
            rapport.append(ma.texte_validation(c.nom, val))
        else:
            rapport.append(f"{c.nom} : pas de validation (aucune observation sur la période de validation)")
            avertissements.append(f"{c.nom} : non validé")
        if port.get("remarque"):
            rapport.append(f"  remarque : {port['remarque']}")
        rapport.append("")

    meta_coef = section_maree.get("coefficient")
    resultat = {"constantes": str(sortie / "constantes.json"), "rapport": str(sortie / "rapport_maree.txt"),
                "ports": [e["nom"] for e in entrees], "avertissements": avertissements}
    atlas = section_maree.get("atlas", [])
    if atlas:
        if not meta_coef or meta_coef.get("port") not in constantes:
            raise ErreurMareeZone("[maree] coefficient = { port = … } doit nommer un port de [[maree.ports]]")
        zone = lire_zone(nom_zone)
        chemin_champ = sortie / "champ_atlas.npz"
        resume = ecrire_champ_atlas(zone, section_maree, atlas, chemin_champ, dossier_telechargements, journal)
        resultat["champ_atlas"] = str(chemin_champ)
        rapport.append(resume)
        rapport.append("")

    # J12 : mentions de source affichées au poste instructeur (titre et licence de chaque source.toml employé).
    attributions = []
    for nom_source in sorted({str(p.get("source", "")) for p in ports} | {str(a.get("source", "")) for a in atlas}):
        try:
            source = md.lire_source(Path(dossier_telechargements) / nom_source)
        except (OSError, ValueError):
            continue
        mention = " — ".join(x for x in (str(source.get("citation") or source.get("titre", "")),
                                          str(source.get("licence", ""))) if x)
        if mention:
            attributions.append(mention)
    document = {
        "format": FORMAT_CONSTANTES, "zone": nom_zone, "port_reference": port_reference,
        "attributions": attributions,
        "convention": ("h(t) = z0 + Σ f·A·cos(V + u − G), hauteurs au-dessus du ZH du port ; G situation rapportée à "
                       "Greenwich et UTC ; f, u de Schureman (pytheas.commun.maree)"),
        "coefficient": meta_coef, "champ_atlas": "champ_atlas.npz" if atlas else None, "ports": entrees,
    }
    (sortie / "constantes.json").write_text(json.dumps(document, ensure_ascii=False, indent=1), encoding="utf-8",
                                            newline="\n")
    rapport += _texte_limites()
    (sortie / "rapport_maree.txt").write_text("\n".join(rapport) + "\n", encoding="utf-8", newline="\n")
    return resultat


def _texte_limites() -> list[str]:
    return [
        "Limites :",
        "- Prédiction astronomique seule : surcotes et décotes météorologiques absentes (elles sont dans l'écart de "
        "validation).",
        "- Seine (Honfleur, Fatouville, Balise A) : la marée y dépend aussi du débit du fleuve, non modélisé ; les "
        "résidus y sont plus forts et l'heure de la PM (tenue du plein) y est mal définie.",
        "- Courants : atlas horaires du SHOM (états moyens de morte-eau et de vive-eau, interpolés linéairement en "
        "coefficient), pas de champ harmonique ouvert ; pas d'atlas en amont de 0,48 E (Seine fluviale).",
        "",
    ]


# ---------------------------------------------------------------------------------------------------------------------
# Champ de courants des atlas du SHOM
# ---------------------------------------------------------------------------------------------------------------------

def lire_atlas(chemin: Path, pas_minutes: int = PAS_MINUTES_DEFAUT) -> md.AtlasCourants:
    """Atlas 2D du SHOM (netCDF-4) : U, V (coeff, temps, profondeur, lat, lon) → AtlasCourants, échéances ramenées à
    des heures relatives à l'étale (le temps de l'atlas compte en minutes depuis l'étale − 6 h)."""
    with md.FichierHdf5(chemin) as f:
        att = f.racine.attributs()
        comment_temps = str(f.racine["time"].attributs().get("comment", ""))
    temps, _ = md.lire_variable_netcdf(chemin, "time")
    coeff, _ = md.lire_variable_netcdf(chemin, "coeff")
    lat, _ = md.lire_variable_netcdf(chemin, "latitude")
    lon, _ = md.lire_variable_netcdf(chemin, "longitude")
    u, _ = md.lire_variable_netcdf(chemin, "U")
    v, _ = md.lire_variable_netcdf(chemin, "V")
    if u.ndim != 5 or u.shape[2] != 1 or u.shape != v.shape:
        raise ErreurMareeZone(f"{chemin} : U, V de forme inattendue {u.shape}")
    minutes = np.asarray(temps, dtype=np.float64)
    if minutes.size and pas_minutes:
        garde = np.isclose(np.mod(minutes, pas_minutes), 0.0)
    else:
        garde = np.ones(minutes.size, dtype=bool)
    heures = minutes[garde] / 60.0 - 6.0
    u = u[:, garde, 0]
    v = v[:, garde, 0]
    if np.any(np.diff(lat) < 0):
        lat, u, v = lat[::-1], u[:, :, ::-1], v[:, :, ::-1]
    return md.AtlasCourants(nom=Path(chemin).name, lat=np.asarray(lat, float), lon=np.asarray(lon, float),
                            heures=heures, etats=np.asarray(coeff, float), u=u, v=v,
                            port_reference=str(att.get("Portref", "")),
                            attributs={"temps": comment_temps, "source": str(att.get("source", "")),
                                       "Release_date": str(att.get("Release_date", "")),
                                       "spacestep": str(att.get("spacestep", ""))})


def _etale_du_fichier(atlas: md.AtlasCourants) -> str:
    texte = atlas.attributs.get("temps", "").upper()
    if " PM" in texte or ":PM" in texte.replace(" ", ""):
        return "PM"
    if " BM" in texte or ":BM" in texte.replace(" ", ""):
        return "BM"
    return "?"


def _echantillonner(atlas: md.AtlasCourants, lat: np.ndarray,
                    lon: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Bilinéaire en (lat, lon) ; valide seulement si les quatre nœuds voisins ont une valeur à toutes les échéances.
    Rend (u, v) de forme (états, échéances, points) et le masque des points valides."""
    la, lo = atlas.lat, atlas.lon
    dla = (la[-1] - la[0]) / (la.size - 1)
    dlo = (lo[-1] - lo[0]) / (lo.size - 1)
    fi = (lat - la[0]) / dla
    fj = (lon - lo[0]) / dlo
    dedans = (fi >= 0) & (fi <= la.size - 1) & (fj >= 0) & (fj <= lo.size - 1)
    i = np.clip(np.floor(fi).astype(np.intp), 0, la.size - 2)
    j = np.clip(np.floor(fj).astype(np.intp), 0, lo.size - 2)
    di = np.clip(fi - i, 0.0, 1.0)
    dj = np.clip(fj - j, 0.0, 1.0)
    valide_noeud = np.all(np.isfinite(atlas.u) & np.isfinite(atlas.v), axis=(0, 1))
    ok = dedans & valide_noeud[i, j] & valide_noeud[i + 1, j] & valide_noeud[i, j + 1] & valide_noeud[i + 1, j + 1]
    res = []
    for x in (atlas.u, atlas.v):
        x = np.nan_to_num(x)
        res.append((1 - di) * (1 - dj) * x[:, :, i, j] + (1 - di) * dj * x[:, :, i, j + 1]
                   + di * (1 - dj) * x[:, :, i + 1, j] + di * dj * x[:, :, i + 1, j + 1])
    return res[0], res[1], ok


def ecrire_champ_atlas(zone: dict, section_maree: dict, atlas_decl: list[dict], chemin: Path,
                       dossier_telechargements: Path = DOSSIER_TELECHARGEMENTS, journal=print) -> str:
    """Écrit champ_atlas.npz ; rend le résumé du rapport.

    Clés : n0, e0, pas (float64 : origine du nœud (0, 0) et pas de la grille du plan de calcul, m) ; heures (H,) :
    échéances en heures relatives à l'étale de référence ; coefficients (2,) : 45 et 95 ; u, v (float32,
    (2, H, lignes, colonnes)) : courant vers l'Est vrai et vers le Nord vrai, m/s, état 0 = morte-eau moyenne, 1 =
    vive-eau moyenne ; masque (bool, (lignes, colonnes)) : vrai où un atlas donne une valeur ; reference (int8,
    (lignes, colonnes)) : indice du port de référence de la case dans references_ports / references_etales (chaînes) ;
    port_coefficient, marnage_ve, marnage_me : échelle du coefficient (voir `pytheas.commun.maree.ReperageAtlas`) ;
    source : citation."""
    champ = section_maree.get("champ", {})
    pas = float(champ.get("pas", PAS_CHAMP_DEFAUT))
    pas_minutes = int(champ.get("pas_minutes", PAS_MINUTES_DEFAUT))
    plan = PlanCalcul(float(zone["centre"]["lat"]), float(zone["centre"]["lon"]))
    emp = zone["emprise"]
    n0, e0 = float(emp["n_min"]), float(emp["e_min"])
    lignes = int(math.floor((float(emp["n_max"]) - n0) / pas)) + 1
    colonnes = int(math.floor((float(emp["e_max"]) - e0) / pas)) + 1
    nn, ee = np.meshgrid(n0 + pas * np.arange(lignes), e0 + pas * np.arange(colonnes), indexing="ij")
    lat, lon = plan.vers_wgs84(nn.ravel(), ee.ravel())
    lat, lon = np.asarray(lat), np.asarray(lon)
    refs: list[tuple[str, str]] = []
    heures_ref = None
    u_tout = v_tout = None
    masque = np.zeros(lat.size, dtype=bool)
    reference = np.zeros(lat.size, dtype=np.int8)
    lignes_rapport = [f"Courants : atlas de courants de marée 2D du SHOM rééchantillonnés au pas de {pas:.0f} m "
                      f"({lignes} × {colonnes} cases), échéances toutes les {pas_minutes} min"]
    citations = []
    for decl in atlas_decl:
        dossier = Path(dossier_telechargements) / decl["source"]
        chemin_nc = md.verifier_fichier(dossier, decl["fichier"])
        atlas = lire_atlas(chemin_nc, pas_minutes)
        etale_fichier = _etale_du_fichier(atlas)
        etale = str(decl.get("etale", "PM"))
        if etale_fichier != etale:
            raise ErreurMareeZone(f"{decl['fichier']} : étale du fichier {etale_fichier} ≠ déclarée {etale}")
        port = str(decl["port_reference"])
        if _normaliser(port) != _normaliser(atlas.port_reference):
            raise ErreurMareeZone(f"{decl['fichier']} : port de référence du fichier {atlas.port_reference!r} "
                                  f"≠ déclaré {port!r}")
        if not np.array_equal(atlas.etats, [45.0, 95.0]):
            raise ErreurMareeZone(f"{decl['fichier']} : états {atlas.etats} au lieu de 45 et 95")
        if heures_ref is None:
            heures_ref = atlas.heures
            u_tout = np.zeros((2, heures_ref.size, lat.size), dtype=np.float32)
            v_tout = np.zeros_like(u_tout)
        elif not np.allclose(heures_ref, atlas.heures):
            raise ErreurMareeZone(f"{decl['fichier']} : échéances différentes des autres atlas")
        if (port, etale) not in refs:
            refs.append((port, etale))
        r = refs.index((port, etale))
        libres = ~masque
        u, v, ok = _echantillonner(atlas, lat[libres], lon[libres])
        idx = np.nonzero(libres)[0][ok]
        u_tout[:, :, idx] = u[:, :, ok]
        v_tout[:, :, idx] = v[:, :, ok]
        masque[idx] = True
        reference[idx] = r
        lignes_rapport.append(f"  {atlas.nom} (référence {etale} {atlas.port_reference}, "
                              f"{atlas.attributs.get('spacestep')}, modèle {atlas.attributs.get('source')}, "
                              f"publié le {atlas.attributs.get('Release_date')}) : {idx.size} cases")
        citations.append(atlas.nom)
        journal(f"  courants : {atlas.nom} → {idx.size} cases")
    coef = section_maree.get("coefficient", {})
    lignes_rapport.append(f"  cases sans courant (terre ou hors atlas) : {int((~masque).sum())} sur {masque.size}")
    vmax = np.max(np.hypot(u_tout[1], v_tout[1]), axis=0)[masque] if masque.any() else np.zeros(1)
    lignes_rapport.append(f"  vitesse maximale en vive-eau moyenne : {float(vmax.max()):.2f} m/s "
                          f"({float(vmax.max()) / 0.514444:.1f} nœuds)")
    np.savez_compressed(
        chemin, n0=np.float64(n0), e0=np.float64(e0), pas=np.float64(pas), heures=heures_ref,
        coefficients=np.array([45.0, 95.0]),
        u=u_tout.reshape(2, -1, lignes, colonnes), v=v_tout.reshape(2, -1, lignes, colonnes),
        masque=masque.reshape(lignes, colonnes), reference=reference.reshape(lignes, colonnes),
        references_ports=np.array([p for p, _ in refs]), references_etales=np.array([e for _, e in refs]),
        port_coefficient=np.array(str(coef.get("port", ""))),
        marnage_ve=np.float64(coef.get("marnage_ve", float("nan"))),
        marnage_me=np.float64(coef.get("marnage_me", float("nan"))),
        source=np.array("Shom, 2026. Atlas de courants de marée 2D au format netcdf, "
                        "https://dx.doi.org/10.17183/ATLASCOURANTS2D_NETCDF (Licence Ouverte 2.0) : "
                        + ", ".join(citations)),
    )
    return "\n".join(lignes_rapport)


def _normaliser(nom: str) -> str:
    import unicodedata
    s = unicodedata.normalize("NFKD", nom).encode("ascii", "ignore").decode().upper()
    for c in ("-", "_", " ", "'"):
        s = s.replace(c, "")
    return s.replace("SURMER", "")
