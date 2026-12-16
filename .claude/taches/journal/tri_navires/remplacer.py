# ETDEL © 2026 — tri des navires : renomme E-Flexer -> Côte d'Opale dans un chantier ; rejouable après une remise à jour sur main
"""python remplacer.py <racine du chantier> [--sec]. Textes seulement ; les retraits et la fiche se font à part."""
import re, subprocess, sys
from pathlib import Path
R = Path(sys.argv[1]); SEC = "--sec" in sys.argv
def git(*a): return subprocess.run(["git", "-C", str(R), *a], capture_output=True, text=True, encoding="utf-8", check=True).stdout
# Archives et consigne de l'orchestrateur : jamais touchées. Table de remplacement et son test : gardent les anciens noms.
HORS = re.compile(r"^(\.claude/|docs/essai_etdel/|CLAUDE\.md$|Pytheas/CHANGELOG\.md$|Pytheas/navires/(ferry_eflexer|petrolier_vlcc|kvlcc2|kvlcc2_l7|ferry_hiroshima|ferry_hiroshima_maquette)/"
                  r"|Pytheas/tests/scenarios/test_navires_remplaces\.py$|Pytheas/tests/banc/empreintes_reference\.json$)")
# Notes, images et sessions dont le nom reste.
GARDES = re.compile(r"eflexer_pas_symetrique|eflexer_(?:profils_classe|trois_quarts_avant|vue_dessus)|\d{6}_port_2000_eflexer_maquette|21\*_manche_eflexer_maquette|contour_contact_eflexer|eflexer_giration_arret|eflexer_pas_regime")
SCENARIOS = re.compile(r"(essai|manche|port_2000)_eflexer_(petits_fonds|maquette|darse|eure)")
# Prose où l'E-Flexer est le navire joué (ailleurs, « E-Flexer » nomme la classe et reste).
PROSE = re.compile(r"^(Pytheas/pytheas/banc_essais/|Pytheas/tests/|docs/(10|20|40|50)_|docs/00_cadre)")
CODE = re.compile(r"^(Pytheas/pytheas/banc_essais/.*\.py|Pytheas/tests/.*\.py)$")
def prose(t):
    for a, b in (("de l'E-Flexer", "du Côte d'Opale"), ("De l'E-Flexer", "Du Côte d'Opale"), ("à l'E-Flexer", "au Côte d'Opale"), ("À l'E-Flexer", "Au Côte d'Opale"),
                 ("l'E-Flexer", "le Côte d'Opale"), ("L'E-Flexer", "Le Côte d'Opale"), ("d'un E-Flexer", "d'un Côte d'Opale")):
        t = t.replace(a, b)
    return re.sub(r"(?<!classe )(?<!Wikipédia \()(?<!\*)E-Flexer(?!-class)", "Côte d'Opale", t)
n = 0
for f in git("ls-files", "-z").split("\0"):
    if not f or HORS.match(f) or Path(f).suffix.lower() in (".glb", ".png", ".webp", ".zip", ".pdf", ".jpg"): continue
    p = R / f
    if not p.is_file(): continue
    o = p.read_bytes()
    if b"lexer" not in o and b"LEXER" not in o: continue
    try: t0 = o.decode("utf-8")
    except UnicodeDecodeError: continue
    gardes = []
    t = GARDES.sub(lambda m: (gardes.append(m.group()), f"\x00{len(gardes) - 1}\x00")[1], t0)
    t = t.replace("ferry_eflexer", "ferry_cote_d_opale")
    t = SCENARIOS.sub(r"\1_cote_d_opale_\2", t)
    if f.endswith(".json") and "exemples_protocole" in f:
        t = t.replace("Ferry classe E-Flexer (estimé)", "Ferry du type Côte d'Opale (modèle Knossos Palace repeint)")
    if "/scenarios/" in f and f.endswith(".toml"):
        t = t.replace("erry classe E-Flexer", "erry du type Côte d'Opale")
    if PROSE.match(f): t = prose(t)
    if CODE.match(f): t = t.replace("EFLEXER", "COTE_D_OPALE").replace("eflexer", "cote_d_opale")
    t = re.sub("\x00(\\d+)\x00", lambda m: gardes[int(m.group(1))], t)
    if t != t0:
        n += 1; print(f)
        if not SEC: p.write_bytes(t.encode("utf-8"))
for f in git("ls-files", "-z").split("\0"):      # fichiers à renommer
    g = SCENARIOS.sub(r"\1_cote_d_opale_\2", f).replace("recherches/ferry_eflexer_estime", "recherches/ferry_cote_d_opale_estime") if f and not HORS.match(f) else f
    if g != f:
        print(f, "->", g)
        if not SEC: git("mv", f, g)
print(n, "fichiers")
