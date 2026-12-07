<!-- ETDEL © 2026 — journal de la tâche pytheas_maree_publication (agent environnement, 21/11/2026) -->
# Marée d'un monde au poste instructeur (`chantier/maree_monde`, a9fc7b7)
- **Fait** : seul `pytheas/serveur/publication_champs.py` change (+78 lignes). `champs.coefficient` = coefficient de l'exercice ; `marees` construit par `_marees_monde` pour un fournisseur portant `monde`.
- **Ports** : ceux de `maree/ports.json` dans l'emprise, au plus 8 (`# ESTIME`, ordre des 3 à 8 constantes d'une zone J12), les plus proches du premier navire ; position (x, y) → (n, e).
- **Hauteurs** : niveau du monde à la position du port (cours d'eau, plans, masques compris) moins le ZH du port (surface `ZH` du dossier de marée si présente, sinon ZH de la zone), cm, pas 600 s. Extrêmes : grille de 120 s, sommet par parabole. Coefficients : PM de Brest à origine + k × période, valeur constante de l'exercice ; `port_coefficient` « Brest » ; sources = celles de `ports.json`.
- **`zh_ign69`** : Phileas le lit comme nombre ou null facultatif, sans autre emploi (grep `Phileas`). Valeur donnée : `niveaux.nm_ign69` de `monde.json` (via `zone.verticale`) + ZH du port ; null si `nm_ign69` manque. Protocole inchangé.
- **Essais** (`essais_maree\essais_publication.py`, `comparer.py`, non versionnés), zone `manche`, Le Havre PM à −1,5 h : `champs` et `marees` passent `lire_message` (20 030 et 7 050 octets) ; 8 ports ; PM du Havre à −1,50 h, 7,94 m (= PM95 3,15 + ZH 4,79) ; zh_ign69 du Havre −4,203 m.
- **Non-régression** : messages `champs` et `marees` des zones `essai`, `le_havre`, `port_2000`, `manche` (marée fixe) identiques avant et après (empreintes) ; quatre sessions de 5 s, rejeu IDENTIQUE au bit près.
- **Limite** : le port du coefficient reste Brest (seul repère des grilles) ; coefficient constant, sans table des PM.

## Références
Utilisés : la tâche ; `pytheas_maree_monde.md` ; `CLAUDE.md` ; `docs/00_cadre.md` § 4.5 ; `docs/30_monde.md` § 7.7 ; `pytheas/commun/protocole.py` (MAREES) ; `Phileas/reseau/protocole.gd`.
Utiles : `maree_monde.py`, `champs.py`, `maree/ports.json` et `monde.json` du monde.
