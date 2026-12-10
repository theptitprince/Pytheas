# ETDEL © 2026 — table des octets d'une fusion : relevé SHA-256 de build/ et classement des écarts avant/après
"""Table des octets d'une fusion (docs/30_monde.md, § 7.8 ; étude monde_automatisation, § 2 et § 5, étape 1) :

    python -m outils.monde_recette.octets --releve avant.sha [--racine <build>]   # relevé hors recette/ et sauvegardes/ (format sha256sum)
    python -m outils.monde_recette.octets --avant a.sha --apres b.sha [--zones z1,z2] [--toml-avant <rev>]
    python -m outils.monde_recette.octets --build-avant <build> --build-apres <build> [--zones …] [--toml-avant <rev>]
                                                                          # relevés faits sur place, « après » borné aux dossiers de tête d'« avant »

Chaque écart (neuf, disparu, changé) est rangé dans une classe attendue ; un écart hors classe arrête l'outil (code 1,
fichiers listés). Classes : tuile neuve, changée ou disparue (fichiers de son dossier ; sa présence ou son absence doit
suivre config/monde.toml) ; couture (terrain.glb des voisines de même niveau d'une tuile touchée, monde.py:15-19) ;
mère de 13 d'une tuile de 15 touchée ; fichiers globaux ; remarquables bati_<n>_<x>_<y>.glb d'une tuile admise ;
--regle-sol : terrain.glb changé ou disparu à altitude.bin inchangé ; --zones : cellules ENC_ROOT (noms de l'exporteur, d'après config/zones/<zone>.toml), derives/<zone>/, apercus/<zone>/ et
rapports/<zone>_*.md des zones nommées ; copie de travail build/enc/ENC_ROOT/<f> dont la cellule du monde (build/monde/ecdis)
est inchangée ou classée ; derives/<zone>/*.gpkg d'une zone non nommée dont toutes les couches sont égales à la lecture
(--build-avant et --build-apres, dossiers build/ des deux relevés ; sans eux, cette classe est vide) ; plans_eau.json si
maree/plans_eau.json a changé depuis --toml-avant ; bati_<z>_<x>_<y>.glb d'une tuile qui recoupe l'emprise d'une zone
nommée. Classes du monde (07/12/2026), chacune sur une cause vérifiable : copie du dépôt (maree/<f> et plans_eau.json
depuis maree/, banque/<f>.glb depuis banque/, remarquables/<n>.glb non bati_ depuis banque/remarquables/) quand la source
du dépôt diffère entre --toml-avant et l'arbre de travail et que le fichier de build/ a ses octets ; banque/catalogue.json
si chaque entrée changée l'a été dans banque/catalogue.json du dépôt ; balisage.json et obstacles.json (flottants compris) si tous les objets changés,
lus dans les deux build/, portent le code d'une zone nommée ; puis banque/catalogue.json et modèle neuf ou disparu de
banque/ nommés par ces objets ; ouvrages.glb et flottants.glb d'une tuile qui recoupe l'emprise d'une zone nommée ;
altitude.* d'une tuile de 15 neuve déjà listée à --toml-avant (non écrite faute de maille) qui recoupe l'emprise d'une
zone nommée ; remarquables/<n>.glb neuf (non bati_) aux octets de banque/remarquables/<n>.glb inchangé au dépôt, nommé
par un placement neuf de l'index dont l'identifiant porte le code d'une zone nommée.
--toml-avant prend une révision de l'ancien historique de Monde (chemins à la racine) ou du dépôt unique (chemins depuis
monde_production). La classe I (écart de comblé de mer d'au plus 0,10 m, § 7.10) n'a pas de place ici : c'est une tolérance de la recette
sur des cotes, sans fichier de sortie mesurable ; cet outil compare des octets. Le relevé des voisines est refait ici (±1) et non par
monde.dependantes : l'importer lirait les grilles."""
import argparse, hashlib, json, re, sqlite3, subprocess, sys, tomllib
from collections import Counter
from pathlib import Path

GLOBAUX = {f"build/monde/{n}" for n in ("monde.json", "tuiles/index.json", "manifeste.json", "paquet.json", "mentions.md",
                                        "ecdis/ENC_ROOT/CATALOG.031")}
TUILE = re.compile(r"build/monde/tuiles/(\d+)/(\d+)/(\d+)/([^/]+)$")
BATI = re.compile(r"build/monde/remarquables/bati_(\d+)_(\d+)_(\d+)\.glb$")
DERIVE = re.compile(r"build/derives/([^/]+)/[^/]+\.gpkg$")
RAPPORT = re.compile(r"build/rapports/([^/]+)\.md$")
ENC = "build/enc/ENC_ROOT/"
ECDIS = "build/monde/ecdis/ENC_ROOT/"
BALISAGE = ("build/monde/balisage.json", "build/monde/obstacles.json")
CATALOGUE = "build/monde/banque/catalogue.json"
MODELE = re.compile(r"build/monde/banque/(.+\.glb)$")
# fichier de build/monde/ copié tel quel d'une source du dépôt (donnees_moteur.monde, generer) : (motif, source)
COPIES = ((re.compile(r"build/monde/maree/([^/]+)$"), "maree/{}"), (re.compile(r"build/monde/plans_eau\.json$"), "maree/plans_eau.json"),
          (MODELE, "banque/{}"), (re.compile(r"build/monde/remarquables/((?!bati_)[^/]+\.glb)$"), "banque/remarquables/{}"))


def releve(racine=Path("build")):
    """{build/<chemin> : SHA-256} des fichiers de racine (un build/ ou une copie figée), hors recette/ et sauvegardes/."""
    return {"build/" + p.relative_to(racine).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(racine.rglob("*")) if p.is_file() and p.relative_to(racine).parts[0] not in ("recette", "sauvegardes")}


def source(k):
    """Source du dépôt dont k est la copie, ou None."""
    for motif_, s in COPIES:
        if r := motif_.match(k):
            return s.format(*r.groups())
    return None


def lire(f):
    return {l[66:].rstrip("\n"): l[:64] for l in Path(f).read_text(encoding="utf-8").splitlines(True) if len(l) > 66}


def listes(texte):
    """Tuiles (z, x, y) des listes tuiles_<z> de toutes les zones d'une fiche du monde."""
    return {(z, x, y) for zone in tomllib.loads(texte)["zones"] for z in (9, 11, 13, 15)
            for x, y in zone.get(f"tuiles_{z}", [])}


def classer(avant, apres, listes_ap, listes_av=None, zones=(), regle_sol=False, connues=(), sur_zone=None, changee=None,
            egal=None, empreinte=None, objets=None, catalogue=None, poses=None):
    """Retourne (lignes, arretes) : lignes = [(état, classe, chemin)], arretes = chemins hors classe.
    connues : noms de toutes les zones (rapports) ; sur_zone(z, x, y) : la tuile recoupe une zone nommée ; changee(s) :
    la source s du dépôt diffère entre la révision d'avant et l'arbre de travail ; empreinte(s) : SHA-256 de s, None si
    absente ; egal(chemin) : dérivé égal à la lecture ; objets(chemin) : pour balisage.json ou obstacles.json, None si un
    objet changé n'est pas d'une zone nommée (ou si aucun ne change), sinon les chemins build/monde/banque/ des modèles des
    objets changés ; catalogue(nommes) : chaque entrée changée de banque/catalogue.json entre les deux build/ a changé au
    dépôt, ou est un modèle neuf ou disparu dont le chemin est dans nommes ; poses(chemin) : un placement neuf d'un objet
    d'une zone nommée nomme ce fichier de remarquables/."""
    ecarts = {k: ("neuf" if k not in avant else "disparu" if k not in apres else "change")
              for k in set(avant) | set(apres) if avant.get(k) != apres.get(k)}
    touchees, ok, listees = set(), {}, set()   # tuile dont altitude.* change ; les écarts d'altitude hors liste arrêtent
    for k, e in ecarts.items():
        m = TUILE.match(k)
        if m and m[4].startswith("altitude."):
            t = tuple(map(int, m.groups()[:3]))
            touchees.add(t)
            bon = (t not in listes_ap) if e == "disparu" else (t in listes_ap and not (e == "neuf" and listes_av and t in listes_av))
            if not bon and e == "neuf" and t[0] == 15 and t in listes_ap and sur_zone and sur_zone(*t):
                listees.add(k)   # déjà listée, non écrite faute de maille, écrite par une zone nommée qui la recoupe
            elif not bon:
                ok[k] = "tuile hors liste"
    meres = {(13, x // 4, y // 4) for z, x, y in touchees if z == 15}
    voisines = {(z, x + i, y + j) for z, x, y in touchees for i in (-1, 0, 1) for j in (-1, 0, 1)}
    admises = touchees | meres
    out, stop, modeles = [], [], set()   # modeles : ceux des objets changés d'un balisage classé
    for k, e in sorted(ecarts.items()):
        m, b = TUILE.match(k), BATI.match(k)
        t = tuple(map(int, m.groups()[:3])) if m else None
        if k in ok: c = None
        elif k in listees: c = "tuile listee (zone nommee)"
        elif m and t in touchees: c = "tuile"
        elif m and t in meres: c = "mere de 13"
        elif m and m[4] == "terrain.glb" and t in voisines: c = "couture (voisine)"
        elif k in GLOBAUX: c = "global"
        elif b and tuple(map(int, b.groups())) in admises: c = "remarquable"
        elif regle_sol and m and m[4] == "terrain.glb" and e != "neuf" and (
                alt := k[:-len("terrain.glb")] + "altitude.bin") in avant and avant[alt] == apres.get(alt):
            c = "regle du sol"   # terrain.glb changé ou disparu, altitude.bin présent et inchangé (général, 26/11/2026)
        elif any(k.startswith(f"build/derives/{z}/") for z in zones) or k in cellules(zones): c = "zone nommee"
        elif any(k.startswith(f"build/apercus/{z}/") for z in zones): c = "apercu"
        elif (r := RAPPORT.match(k)) and rapport_de(r[1], connues or zones) in zones: c = "rapport"
        elif (s := source(k)) and changee and changee(s) and empreinte(s) == apres.get(k): c = f"copie de {s} (change au depot)"
        elif e == "neuf" and s and s.startswith("banque/remarquables/") and empreinte and empreinte(s) == apres.get(k) \
                and poses and poses(k): c = "remarquable pose par une zone nommee"
        elif k == CATALOGUE and catalogue and catalogue(set()): c = "catalogue (entrees changees au depot)"
        elif k in BALISAGE and objets and (n := objets(k)) is not None: modeles |= n; c = "balisage des zones nommees"
        elif b and sur_zone and sur_zone(*map(int, b.groups())): c = "bati (tuile d'une zone nommee)"
        elif m and m[4] in ("ouvrages.glb", "flottants.glb") and sur_zone and sur_zone(*t): c = "ouvrages (tuile d'une zone nommee)"
        elif (d := DERIVE.match(k)) and d[1] not in zones and egal and e == "change" and egal(k): c = "derive egal a la lecture"
        else: c = None
        (out if c else stop).append((e, c, k))
    for ligne in [l for l in stop if l[2] == CATALOGUE and catalogue and catalogue(modeles) or l[2] in modeles and l[0] != "change"]:
        stop.remove(ligne)   # modèle neuf ou disparu, et le catalogue, nommés par un objet changé d'un balisage classé
        out.append((ligne[0], "modele du balisage classe", ligne[2]))
    classes = {k for _, _, k in out}   # copie de travail : sa cellule du monde est inchangée ou classée
    for ligne in [l for l in stop if l[2].startswith(ENC)]:
        mon = ECDIS + ligne[2][len(ENC):]
        if mon not in ecarts or mon in classes:
            stop.remove(ligne)
            out.append((ligne[0], "copie de travail", ligne[2]))
    return out, stop


def rapport_de(nom, connues):
    """Zone d'un rapport <zone>_<suite> : la plus longue des zones connues dont le nom ouvre le sien."""
    return max((z for z in connues if nom == z or nom.startswith(z + "_")), key=len, default=None)


def tuile_sur_zone(zones):
    """sur_zone(z, x, y) : la tuile recoupe l'emprise [emprise] d'une fiche de zone nommée (Lambert Manche)."""
    import shapely
    from outils.monde_3d import pyramide   # import tardif : chargement lourd
    boites = []
    for z in zones:
        e = tomllib.loads(Path(f"config/zones/{z}.toml").read_text(encoding="utf-8"))["emprise"]
        boites.append(shapely.box(e["x_min"], e["y_min"], e["x_max"], e["y_max"]))
    return lambda z, x, y: any(b.intersects(shapely.Polygon(pyramide.contour(z, x, y))) for b in boites)


def gpkg_egal(av, ap):
    """Deux GeoPackage ont les mêmes couches, lignes comprises (date de dernière modification et index spatiaux exclus)."""
    def lire(f):
        c = sqlite3.connect(Path(f).resolve().as_uri() + "?mode=ro", uri=True)
        try:
            t = [r[0] for r in c.execute("select table_name from gpkg_contents order by 1")]
            return {n: sorted(map(repr, c.execute(f'select * from "{n}"'))) for n in t}
        finally:
            c.close()
    return lire(av) == lire(ap)


def cellules(zones):
    """Chemins ENC_ROOT des cellules des zones nommées, noms de l'exporteur (§ 7.3.5), une par bande 1 à 6."""
    if not zones:
        return set()
    from outils.monde_s57.exporteur import nom_cellule   # import tardif : l'exporteur charge numpy, rasterio...
    fiches = {z: tomllib.loads(Path(f"config/zones/{z}.toml").read_text(encoding="utf-8")) for z in zones}
    return {f"build/monde/ecdis/ENC_ROOT/{nom_cellule(z, f, b)}" for z, f in fiches.items() for b in range(1, 7)}


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8")
    return r.stdout.strip() if r.returncode == 0 else None


def au_commit(rev, chemin):
    """rev:chemin d'un fichier de monde_production, que rev soit du dépôt unique (rev:./…) ou de l'ancien historique de
    Monde (fichiers à la racine)."""
    if git("rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}") is None:
        raise SystemExit(f"révision illisible : {rev}")
    return f"{rev}:./{chemin}" if git("rev-parse", "--verify", "--quiet", f"{rev}:./") else f"{rev}:{chemin}"


def depot(rev):
    """(changee, empreinte) des sources du dépôt, d'après l'arbre de travail (c'est lui que la chaîne a lu)."""
    def changee(s):
        actuel = git("hash-object", "--", s) if Path(s).is_file() else None
        return actuel != git("rev-parse", "--verify", "--quiet", au_commit(rev, s))
    return changee, lambda s: hashlib.sha256(Path(s).read_bytes()).hexdigest() if Path(s).is_file() else None


def objets_lus(builds, codes):
    """objets(chemin) de classer : chemins des modèles des objets changés, None si un objet changé est hors des codes."""
    def lire_(b, rel):
        p = Path(b) / rel
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    def objets(k):
        a, b = (lire_(d, k[6:]).get("objets", {}) for d in builds)
        changes = {i for i in a.keys() | b.keys() if a.get(i) != b.get(i)}
        if hors := sorted(i for i in changes if i.split("-")[0] not in codes):
            print(f"{k} : {len(hors)} objet(s) changé(s) hors des zones nommées : {', '.join(hors[:10])}", file=sys.stderr)
        if hors or not changes:   # octets changés sans objet changé : aucune cause
            return None
        cat = {m: e for d in builds for m, e in lire_(d, "monde/banque/catalogue.json").get("modeles", {}).items()}
        return {f"build/monde/banque/{cat[e['modele']]['chemin']}" for o in (a, b) for i in changes
                if (e := o.get(i)) and e.get("modele") in cat}
    return objets


def poses_lues(builds, codes):
    """poses(chemin) de classer : un placement de l'index d'après, absent de l'index d'avant, dont l'identifiant porte un
    des codes, nomme le fichier."""
    av, ap = (json.loads(p.read_text(encoding="utf-8")).get("placements", {}) if (p := Path(b) / "monde/tuiles/index.json")
              .exists() else {} for b in builds)
    return lambda k: any(i not in av and i.split("-")[0] in codes and p.get("fichier") == k.removeprefix("build/monde/")
                         for i, p in ap.items())


def catalogue_lu(builds, rev):
    """catalogue(nommes) de classer, d'après les catalogues des deux build/ et banque/catalogue.json du dépôt."""
    def modeles(p):
        return json.loads(Path(p).read_text(encoding="utf-8")).get("modeles", {}) if Path(p).exists() else {}
    av, ap = (modeles(Path(b) / "monde/banque/catalogue.json") for b in builds)
    dep_ap = json.loads(Path("banque/catalogue.json").read_text(encoding="utf-8")) if Path("banque/catalogue.json").exists() else {}
    dep_av = json.loads(git("show", au_commit(rev, "banque/catalogue.json")) or "{}") if rev else dep_ap
    def catalogue(nommes):
        return all(dep_av.get(m) != dep_ap.get(m) or (m not in av or m not in ap)
                   and f"build/monde/banque/{(av.get(m) or ap.get(m))['chemin']}" in nommes
                   for m in av.keys() | ap.keys() if av.get(m) != ap.get(m))
    return catalogue


def motif(k):
    return re.sub(r"(tuiles)/(\d+)/\d+/\d+", r"\1/\2/*/*", re.sub(r"bati_(\d+)_\d+_\d+", r"bati_\1_*_*", k))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--releve")
    ap.add_argument("--racine", default="build", help="avec --releve : dossier relevé (build/ ou une copie figée)")
    ap.add_argument("--avant")
    ap.add_argument("--apres")
    ap.add_argument("--zones", default="")
    ap.add_argument("--regle-sol", action="store_true", help="admet tout terrain.glb changé ou disparu dont l'altitude.bin est inchangé")
    ap.add_argument("--build-avant", help="build/ du relevé --avant (lecture des dérivés de zones non nommées)")
    ap.add_argument("--build-apres", default="build")
    ap.add_argument("--toml-avant", help="révision (dépôt unique ou ancien historique) dont config/monde.toml, maree/ et "
                                         "banque/ donnent l'état d'avant")
    a = ap.parse_args()
    if a.releve:
        Path(a.releve).write_text("".join(f"{h} *{k}\n" for k, h in releve(Path(a.racine)).items()), encoding="utf-8")
        return 0
    if not (a.avant or a.build_avant):
        ap.error("--avant ou --build-avant")
    avant = lire(a.avant) if a.avant else releve(Path(a.build_avant))
    apres = lire(a.apres) if a.apres else releve(Path(a.build_apres))
    tetes = {k.split("/")[1] for k in avant}
    if hors := sorted({k.split("/")[1] for k in apres} - tetes):
        print(f"après borné aux dossiers de tête d'avant ({', '.join(sorted(tetes))}) ; non comparés : {', '.join(hors)}")
        apres = {k: h for k, h in apres.items() if k.split("/")[1] in tetes}
    av, changee, empreinte = None, None, None
    if a.toml_avant:
        av = listes(subprocess.run(["git", "show", au_commit(a.toml_avant, "config/monde.toml")], capture_output=True,
                                   text=True, encoding="utf-8", check=True).stdout)
        changee, empreinte = depot(a.toml_avant)
    zones = [z for z in a.zones.split(",") if z]
    egal = None
    if a.build_avant:
        egal = lambda k: (Path(a.build_avant) / k[6:]).exists() and (Path(a.build_apres) / k[6:]).exists() and gpkg_egal(
            Path(a.build_avant) / k[6:], Path(a.build_apres) / k[6:])
    objets, poses, catalogue = None, None, catalogue_lu((a.build_avant, a.build_apres), a.toml_avant) if a.build_avant else None
    if a.build_avant and zones:
        codes = {tomllib.loads(Path(f"config/zones/{z}.toml").read_text(encoding="utf-8"))["zone"]["code"] for z in zones}
        objets = objets_lus((a.build_avant, a.build_apres), codes)
        poses = poses_lues((a.build_avant, a.build_apres), codes)
    connues = [p.stem for p in Path("config/zones").glob("*.toml")]
    lignes, stop = classer(avant, apres, listes(Path("config/monde.toml").read_text(encoding="utf-8")), av,
                           zones, a.regle_sol, connues, tuile_sur_zone(zones) if zones else None, changee, egal, empreinte,
                           objets, catalogue, poses)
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
