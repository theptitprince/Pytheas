# ETDEL © 2026 — table des octets d'une fusion : relevé SHA-256 de build/ et classement des écarts avant/après
"""Table des octets d'une fusion (docs/30_monde.md, § 7.8 ; étude monde_automatisation, § 2 et § 5, étape 1) :

    python -m outils.monde_recette.octets --releve avant.sha            # relevé de build/ hors build/recette/ (format sha256sum)
    python -m outils.monde_recette.octets --avant a.sha --apres b.sha [--zones z1,z2] [--toml-avant <commit>]

Chaque écart (neuf, disparu, changé) est rangé dans une classe attendue ; un écart hors classe arrête l'outil (code 1,
fichiers listés). Classes : tuile neuve, changée ou disparue (fichiers de son dossier ; sa présence ou son absence doit
suivre config/monde.toml) ; couture (terrain.glb des voisines de même niveau d'une tuile touchée, monde.py:15-19) ;
mère de 13 d'une tuile de 15 touchée ; fichiers globaux ; remarquables bati_<n>_<x>_<y>.glb d'une tuile admise ;
--regle-sol : terrain.glb changé ou disparu à altitude.bin inchangé ; --zones : cellules ENC_ROOT (noms de l'exporteur, d'après config/zones/<zone>.toml) et derives/<zone>/ des zones nommées. Le relevé des voisines est refait ici (±1) et non par
monde.dependantes : l'importer lirait les grilles."""
import argparse, hashlib, re, subprocess, sys, tomllib
from collections import Counter
from pathlib import Path

GLOBAUX = {f"build/monde/{n}" for n in ("monde.json", "tuiles/index.json", "manifeste.json", "paquet.json", "mentions.md",
                                        "ecdis/ENC_ROOT/CATALOG.031")}
TUILE = re.compile(r"build/monde/tuiles/(\d+)/(\d+)/(\d+)/([^/]+)$")
BATI = re.compile(r"build/monde/remarquables/bati_(\d+)_(\d+)_(\d+)\.glb$")


def releve(racine=Path("build")):
    return {p.as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(racine.rglob("*"))
            if p.is_file() and "recette" not in p.relative_to(racine).parts[:1]}


def lire(f):
    return {l[66:].rstrip("\n"): l[:64] for l in Path(f).read_text(encoding="utf-8").splitlines(True) if len(l) > 66}


def listes(texte):
    """Tuiles (z, x, y) des listes tuiles_<z> de toutes les zones d'une fiche du monde."""
    return {(z, x, y) for zone in tomllib.loads(texte)["zones"] for z in (9, 11, 13, 15)
            for x, y in zone.get(f"tuiles_{z}", [])}


def classer(avant, apres, listes_ap, listes_av=None, zones=(), regle_sol=False):
    """Retourne (lignes, arretes) : lignes = [(état, classe, chemin)], arretes = chemins hors classe."""
    ecarts = {k: ("neuf" if k not in avant else "disparu" if k not in apres else "change")
              for k in set(avant) | set(apres) if avant.get(k) != apres.get(k)}
    touchees, ok = set(), {}   # tuile dont altitude.* change ; les écarts d'altitude hors liste arrêtent
    for k, e in ecarts.items():
        m = TUILE.match(k)
        if m and m[4].startswith("altitude."):
            t = tuple(map(int, m.groups()[:3]))
            touchees.add(t)
            bon = (t not in listes_ap) if e == "disparu" else (t in listes_ap and not (e == "neuf" and listes_av and t in listes_av))
            if not bon:
                ok[k] = "tuile hors liste"
    meres = {(13, x // 4, y // 4) for z, x, y in touchees if z == 15}
    voisines = {(z, x + i, y + j) for z, x, y in touchees for i in (-1, 0, 1) for j in (-1, 0, 1)}
    admises = touchees | meres
    out, stop = [], []
    for k, e in sorted(ecarts.items()):
        m, b = TUILE.match(k), BATI.match(k)
        t = tuple(map(int, m.groups()[:3])) if m else None
        if k in ok: c = None
        elif m and t in touchees: c = "tuile"
        elif m and t in meres: c = "mere de 13"
        elif m and m[4] == "terrain.glb" and t in voisines: c = "couture (voisine)"
        elif k in GLOBAUX: c = "global"
        elif b and tuple(map(int, b.groups())) in admises: c = "remarquable"
        elif regle_sol and m and m[4] == "terrain.glb" and e != "neuf" and (
                alt := k[:-len("terrain.glb")] + "altitude.bin") in avant and avant[alt] == apres.get(alt):
            c = "regle du sol"   # terrain.glb changé ou disparu, altitude.bin présent et inchangé (général, 26/11/2026)
        elif any(k.startswith(f"build/derives/{z}/") for z in zones) or k in cellules(zones): c = "zone nommee"
        else: c = None
        (out if c else stop).append((e, c, k))
    return out, stop


def cellules(zones):
    """Chemins ENC_ROOT des cellules des zones nommées, noms de l'exporteur (§ 7.3.5), une par bande 1 à 6."""
    if not zones:
        return set()
    from outils.monde_s57.exporteur import nom_cellule   # import tardif : l'exporteur charge numpy, rasterio...
    fiches = {z: tomllib.loads(Path(f"config/zones/{z}.toml").read_text(encoding="utf-8")) for z in zones}
    return {f"build/monde/ecdis/ENC_ROOT/{nom_cellule(z, f, b)}" for z, f in fiches.items() for b in range(1, 7)}


def motif(k):
    return re.sub(r"(tuiles)/(\d+)/\d+/\d+", r"\1/\2/*/*", re.sub(r"bati_(\d+)_\d+_\d+", r"bati_\1_*_*", k))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--releve")
    ap.add_argument("--avant")
    ap.add_argument("--apres")
    ap.add_argument("--zones", default="")
    ap.add_argument("--regle-sol", action="store_true", help="admet tout terrain.glb changé ou disparu dont l'altitude.bin est inchangé")
    ap.add_argument("--toml-avant", help="commit dont config/monde.toml donne l'état d'avant")
    a = ap.parse_args()
    if a.releve:
        Path(a.releve).write_text("".join(f"{h} *{k}\n" for k, h in releve().items()), encoding="utf-8")
        return 0
    av = None
    if a.toml_avant:
        av = listes(subprocess.run(["git", "show", f"{a.toml_avant}:config/monde.toml"], capture_output=True, text=True,
                                   encoding="utf-8", check=True).stdout)
    lignes, stop = classer(lire(a.avant), lire(a.apres), listes(Path("config/monde.toml").read_text(encoding="utf-8")), av,
                           [z for z in a.zones.split(",") if z], a.regle_sol)
    for (e, c, m), n in sorted(Counter((e, c, motif(k)) for e, c, k in lignes).items()):
        print(f"{n:5d} {e:8s} {c:18s} {m}")
    if stop:
        print(f"ARRET : {len(stop)} écart(s) hors classe", file=sys.stderr)
        for e, _, k in stop:
            print(f"  {e:8s} {k}", file=sys.stderr)
        return 1
    print(f"ADMIS : {len(lignes)} écart(s), tous classés")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
