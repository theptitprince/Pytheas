# ETDEL © 2026 — tri des navires : identifiants, scénarios et textes au type et à la longueur ; rejouable après une remise à jour sur main
"""python remplacer.py <racine du chantier> [--sec]. Part de l'état d'avant (E-Flexer) comme de l'état courant. Les fiches retirées, les
tableaux du document 40, les README et le CHANGELOG se font à la main."""
import re, subprocess, sys
from pathlib import Path
R = Path(sys.argv[1]); SEC = "--sec" in sys.argv
def git(*a): return subprocess.run(["git", "-C", str(R), *a], capture_output=True, text=True, encoding="utf-8", check=True).stdout
NOUVEAUX = {"ferry_eflexer": "ferry_215", "ferry_cote_d_opale": "ferry_215", "ferry_barfleur": "ferry_158", "ferry_pride_of_kent": "ferry_180",
            "ferry_hiroshima": "ferry_108", "roulier_coraggio": "roulier_199", "transporteur_voitures_k": "porte_voitures_200",
            "conteneurs_blandine_delmas": "conteneurs_176", "conteneurs_elance": "conteneurs_294", "conteneurs_cma_cgm_marco_polo": "conteneurs_396",
            "petrolier_panamax": "petrolier_260", "peche_chalutier_20m": "chalutier_20", "peche_chalutier_use": "chalutier_24", "peche_chalutier": "chalutier_16",
            "petrolier_vlcc": "petrolier"}      # petrolier_vlcc : le gabarit de Phileas (le navire du même nom est retiré)
NOMS = {"ferry_215": "Ferry 215 m", "ferry_158": "Ferry 158 m", "ferry_180": "Ferry 180 m", "ferry_108": "Ferry 108 m", "ferry_hiroshima_maquette": "Maquette de ferry 3 m",
        "roulier_199": "Roulier 199 m", "porte_voitures_200": "Porte-voitures 200 m", "conteneurs_176": "Porte-conteneurs 176 m", "conteneurs_294": "Porte-conteneurs 294 m",
        "conteneurs_396": "Porte-conteneurs 396 m", "petrolier_260": "Pétrolier 260 m", "chalutier_16": "Chalutier 16 m", "chalutier_20": "Chalutier 20 m",
        "chalutier_24": "Chalutier 24 m", "kvlcc2": "VLCC 320 m", "kvlcc2_l7": "Maquette de VLCC 7 m"}
TITRES = ["Ferry classe E-Flexer (estimé)", "Ferry du type Côte d'Opale (modèle Knossos Palace repeint)"]
IDS = re.compile(r"(?:(?<![a-z0-9_])|(?<=fiche_))(" + "|".join(sorted(NOUVEAUX, key=len, reverse=True)) + r")(?!_maquette|_20m|_use|[a-z])")
HORS = re.compile(r"^(\.claude/|docs/essai_etdel/|CLAUDE\.md$|Pytheas/CHANGELOG\.md$|Pytheas/navires/(ferry_eflexer|petrolier_vlcc)/|Pytheas/monde|Pytheas/tests/scenarios/test_navires_remplaces\.py$)")
GARDES = re.compile(r"eflexer_pas_symetrique|eflexer_(?:profils_classe|trois_quarts_avant|vue_dessus)|\d{6}_port_2000_eflexer_maquette|21\*_manche_eflexer_maquette|contour_contact_eflexer|eflexer_giration_arret|eflexer_pas_regime"
                    r"|NAVIRES_REMPLACES = \{[^}]*\}")
SCENARIOS = re.compile(r"(essai|manche|port_2000)_(?:eflexer|cote_d_opale)_(petits_fonds|maquette|darse|eure)")
PROSE = re.compile(r"^(Pytheas/pytheas/banc_essais/|Pytheas/tests/|docs/(10|20|40|50)_|docs/00_cadre)")
CODE = re.compile(r"^(Pytheas/pytheas/banc_essais/.*\.py|Pytheas/tests/.*\.py)$")
BATEAU = r"(?:E-Flexer|Côte d'Opale)"
def prose(t):
    for a, b in ((r"\bde l'E-Flexer\b", "du ferry de 215 m"), (r"\bDe l'E-Flexer\b", "Du ferry de 215 m"), (r"\bà l'E-Flexer\b", "au ferry de 215 m"), (r"\bl'E-Flexer\b", "le ferry de 215 m"),
                 (r"\bL'E-Flexer\b", "Le ferry de 215 m"), (rf"\b([Dd]u|[Aa]u|[Ll]e|d'un|[Uu]n) (?<!\*){BATEAU}\b", r"\1 ferry de 215 m")):
        t = re.sub(a, b, t)
    return re.sub(r"(?<!classe )(?<!type )(?<!Wikipédia \()(?<!\*)(?:E-Flexer(?!-class)|Côte d'Opale(?! pour les trois| delivered))", "Ferry 215 m", t)
n = 0
for f in git("ls-files", "-z").split("\0"):
    if not f or HORS.match(f) or Path(f).suffix.lower() in (".glb", ".png", ".webp", ".zip", ".pdf", ".jpg", ".avif"): continue
    p = R / f
    if not p.is_file(): continue
    try: t0 = p.read_bytes().decode("utf-8")
    except UnicodeDecodeError: continue
    gardes = []
    t = GARDES.sub(lambda m: (gardes.append(m.group()), f"\x00{len(gardes) - 1}\x00")[1], t0)
    t = SCENARIOS.sub(r"\1_ferry_215_\2", t)
    t = IDS.sub(lambda m: NOUVEAUX[m.group(1)], t)
    t = re.sub(r"(?<![a-z0-9_])ferry_215_estime", "ferry_215_estime", t)
    if f.endswith(".json") and "exemples_protocole" in f:
        for a in TITRES: t = t.replace(a, NOMS["ferry_215"])
        t = re.sub(r'(titre\\?": ?\\?")KVLCC2(\\?")', r"\1VLCC 320 m\2", t)
    if "/scenarios/" in f and f.endswith(".toml"):
        t = re.sub(r"erry (?:classe E-Flexer|du type Côte d'Opale)", "erry de 215 m", t)
    if PROSE.match(f): t = prose(t)
    if CODE.match(f): t = re.sub("EFLEXER|COTE_D_OPALE", "FERRY_215", t); t = re.sub("eflexer|cote_d_opale", "ferry_215", t)
    m = re.match(r"Pytheas/navires/(\w+)/navire\.toml$", f)
    if m:      # nom affiché, et le même dans l'en-tête des fiches estimées
        nom = NOMS[NOUVEAUX.get(m.group(1), m.group(1))]
        t = re.sub(r'(?m)^(# ETDEL © 2026 — ).* : navire simulable', lambda k: f"{k.group(1)}{nom} : navire simulable", t, count=1)
        t = re.sub(r'(?ms)^(\[identite\]\r?\n(?:(?!\[).*?\n)*?)nom = "[^"\n]*"', lambda k: f'{k.group(1)}nom = "{nom}"', t, count=1)
    t = re.sub("\x00(\\d+)\x00", lambda m: gardes[int(m.group(1))], t)
    if t != t0:
        n += 1; print(f)
        if not SEC: p.write_bytes(t.encode("utf-8"))
for f in git("ls-files", "-z").split("\0"):      # dossiers et fichiers à renommer
    if not f or HORS.match(f): continue
    g = SCENARIOS.sub(r"\1_ferry_215_\2", f)
    g = re.sub(r"^(Pytheas/navires/)(\w+)/", lambda m: f"{m.group(1)}{NOUVEAUX.get(m.group(2), m.group(2))}/", g)
    g = re.sub(r"recherches/ferry_(?:eflexer|cote_d_opale)_estime", "recherches/ferry_215_estime", g)
    if g != f:
        print(f, "->", g)
        if not SEC: (R / g).parent.mkdir(parents=True, exist_ok=True); git("mv", f, g)
print(n, "fichiers")
