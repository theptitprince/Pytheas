<!-- ETDEL © 2026 — journal de la tâche monde_maree_portes_l1 (agent monde_socle) -->
# Marée : portes d'écluse dans plans_eau.json (`chantier/maree_plans_eau`, L1)
Fusion de `chantier/3D` en avance rapide. `plans_eau()` renvoie en plus `portes` (clé facultative, format 1 inchangé) via `portes_livrees()` : id, nom, segment (Lambert, 2 décimales), entre, `mats` si présent ; triées par id.
Essai : `portes_livrees` ajoutée à `maree_plans_eau_essai.py` (tri, mats facultatif, arrondi), passé avec les essais existants.
Portes livrées (10), mats oui/non : HBF-PORTE-0001 (PLANS-0002, mer) oui ; 0002 (PLANS-0002, PLANS-0001) oui ; 0003 (PLANS-0003, PDM-PLANS-0001) oui ; 0004 (PLANS-0003, PLANS-0001) non ; 0005 (PLANS-0001, mer) non ; 0006 (PLANS-0001, mer) non ; PDM-PORTE-0001 (PDM-PLANS-0002, mer) oui ; 0002 (PDM-PLANS-0002, PDM-PLANS-0001) non ; 0003 (PDM-PLANS-0003, mer) non ; 0004 (PDM-PLANS-0003, PDM-PLANS-0001) non.
Contrôles : plans_eau.json sans `portes` égal au JSON d'avant (HEAD) ; `fleuves.json` aux mêmes octets (sha256). Moteur Pytheas `main` (PYTHEAS_MAREE_ESSAI, `maree_monde`, zone factice) : 7 plans et 3 masques dans les deux cas, plans égaux, niveaux identiques à 400 points × 4 instants.
La version du monde changera (plans_eau.json modifié). Non fait : lecture des portes par le moteur (hors tâche), `--controle`, images. Python : `Monde\.venv`, `build\` relié par jonction à celui de `maree_seine` puis ôté.

## Références
Utilisés : la tâche ; `docs/10_physique.md` § 5.8 ; `maree_monde.py` (Pytheas) ; journal `monde_maree_plans_eau`.
Utiles : `docs/30_monde.md` § 7.12.1.
