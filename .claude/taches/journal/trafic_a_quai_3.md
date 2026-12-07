<!-- ETDEL © 2026 — compte rendu : trafic, état « à quai », étape 3 (déplacement) -->
# Trafic à quai — étape 3 : déplacement (17/11/2026)

Chantier `chantiers\instructeur` (`pytheas.__file__` = chantier). Rien de commité, pas de `git stash`, aucun serveur, aucune fenêtre.

## Fichiers et lignes
- `pytheas/serveur/salle.py`, `Salle.deplacer` (l. 849-900) : docstring complétée ; si le navire est au monde et porte `discrets["quai"]` (l. 877-885), `exercice.accoster(...)` remplace `controler_position` (il l'appelle lui-même), avec la même fonction `hauteurs_eau` que `_preparer_navire` ; lat, lon et cap vrai du journal sont recalculés de la position collée ; vitesse = 0. Les `ErreurBibliotheque` sont déjà converties en `ErreurPreparation` (motif) : refus, navire inchangé (rien n'est déposé dans le monde). Navire sans `quai` : code d'avant.
- `tests/scenarios/test_trafic_a_quai.py` : un test neuf `test_deplacer_a_quai_recolle_ou_refuse_sinon_inchange` (fin du fichier).

## Appelants lus
`reseau.py` l. 1719 (message `deplacer`, seul appelant de `Salle.deplacer`) ; `Monde.deplacer` (monde.py l. 589, reçoit la position collée, journalisée par `etat_deplace` : rejeu au bit près) ; `rejouer.py` l. 568 (rejoue ce que le monde a journalisé, donc la position collée) ; `preparation_deplacee` (préparation, hors exercice : non touché).

## Vitesse
À quai : 0, comme à la pose (étape 2, `vitesse = 0.0 if a_quai`) ; la vitesse demandée par l'instructeur est ignorée pour un navire portant `quai`.

## Vérifications
`D:\CLAUDE_CODE\_SIMU\chantiers\instructeur\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests/scenarios tests/serveur/test_trafic_statut.py tests/serveur/test_deroule.py tests/serveur/test_salle_cabine.py tests/serveur/test_instructeur_cabines.py tests/serveur/test_prise_commande.py` : 237 passed (premier passage, 1 échec du test neuf, tolérance corrigée) ; version corrigée ci-dessous. Le test couvre : déplacement le long du quai (recollé, vitesse nulle), à deux largeurs (refusé avec motif, empreinte inchangée), navire non à quai (déplacé tel quel).

## Correction (17/11/2026) : les 0,4 mm
Ce n'était ni arrondi, ni aller-retour WGS84, ni mouvement illustratif, ni dérive : l'état après déplacement est égal au bit près au résultat d'`accoster` et aux valeurs de `journal_deplacements` (écarts 0.0 sur trois pas). Le quai de l'Atlantique compte quatre segments de 191,5 m de caps voisins (4,0724132, 4,0724515, 4,0724459, 4,0724370 rad) ; `accoster` retient celui du cap posé (3e), alors que `atlantique()` du test (`max` à égalité de longueur) rend le 2e : écart de cap 5,6e-6 rad × ~76 m jusqu'au pied = 0,426 mm, exactement l'écart mesuré (-0,00042588 m). Le seuil du test n'est plus desserré : comparaison au journal à l'égalité exacte, face retenue par `face_retenue` à moins de 1e-9, immobilité d'un pas à l'autre au bit près, refus sans déplacement en attente. Test neuf de rejeu depuis `journal_deplacements` (empreintes identiques). Résultat : 239 passed (80 s) sur `tests/scenarios` et les 5 fichiers serveur cités.

## Défauts pris / douteux
- Un navire ayant `quai` mais déjà « route » (appareillé, avant son premier point) est recollé et arrêté comme un navire à quai.
- Un PNJ ajouté en pause (pas encore dans `monde.etats`) n'est pas recollé : contrôle ordinaire.
- Rejeu : essayé dans le test (monde rejoué depuis `journal_deplacements`), pas par `rejouer` sur session réelle. Pas de lancement réel.

## Références
**Documents utilisés** : `CLAUDE.md` ; `.claude/taches/trafic_a_quai.md` ; `journal/trafic_a_quai_2.md` ; code cité.
**Documents utiles** : `docs/50_postes.md` § 9 ; `docs/00_cadre.md` § 4.8.
