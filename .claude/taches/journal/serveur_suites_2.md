# Rapport — serveur_suites_2 (11/11/2026)

Aucun commit. `physique/machine.py` et `physique/helices.py` non touchés.

## Fichiers
- `pytheas/commun/protocole.py` : `ais`, `anemometre`, `magnetique` retirés de FENETRES_INSTRUMENTS (et donc de FENETRES et FENETRES_ONGLETS) ; ils restent dans INSTRUMENTS. `ALARME_AIS_CPA` retiré, `ALARME_PILOTE_SOURCE = "pilote:source"` ajouté, `etat_pilote.pilote.source_absente` (booléen, défaut false). Nouveau `FENETRES_RETIREES` (rôle retiré → remplaçant) ; `motif_fenetre` refuse ces rôles, seuls ou regroupés : « rôle de fenêtre « ais » retiré : prendre « fa170 » ».
- `pytheas/serveur/cabines.py` : une configuration enregistrée qui nomme un rôle retiré est refusée avec le même motif, au lieu de « inconnu ».
- `PROTOCOLE_RESEAU.md` : ligne d'historique « En cours (11/11/2026) », § 3.1, tables des constantes, `acquitter`, `pilote` (source absente), `etat_pilote` (champ et trame d'exemple). Trames : `accuse_pilote`, `etat_pilote`, `etat_pilote_minimal`, `etat_pilote_rayon` (forme lue + `source_absente`), nouveau `etat_pilote_source_absente.json`.
- `pytheas/serveur/pilote.py` : `regler(..., absentes)` refuse le passage en mode cap et le passage à une source absente (le reste du réglage s'applique). `surveiller_source` repasse en HAND si la source disparaît en AUTO. `source_retenue` donne la source dont il faut prendre les mesures. Le champ `source_absente` n'est écrit que s'il est vrai : sans source manquante, l'état ne change pas d'un bit.
- `pytheas/serveur/monde.py` : `instruments` (posé par l'exercice) et `sources_absentes()`. Le pilote est surveillé à chaque pas dans `_piloter`. Les réglages des cabines sont relevés au début du pas sous le verrou ; un réglage noté après ce relevé est journalisé au pas suivant (`_pas_entame`), sinon le rejeu divergerait. `regler_route` admet un PNJ ajouté dans la même pause (point 3).
- `scenario/exercice.py` (`monde.instruments`), `reseau.py` (accusé du pilote calculé avec les sources absentes), `salle.py` (`regler_route` passe par `monde.present`).
- `feux_navire.py` : docstring du feu de manœuvre corrigée. `README.md` et `README.en.md` : `--seuil-hsq` donne le défaut de l'alarme du sondeur (6 m sans l'option).
- Phileas : `reseau/protocole.gd` (ALARME_PILOTE_SOURCE, `EtatPilote.source_absente`, lecture du champ) ; `onglet_pilote.gd` et `appareil_navipilot.gd` : alarme `pilote:source` relevée et acquittée comme OFF HDG, voyant ou ligne d'alarme « HDG FAIL ».
- Tests : `test_protocole.py` (assertion sur STATUTS_AIS retirée), `test_droits.py` et `test_salle_cabine.py` (`ais` devient `fa170`, `anemometre` devient `rd33`), `test_roles.py` (refus des rôles retirés), `test_pilote.py` (4 tests de source absente), `test_contact.py` (réécrit selon le § 5.10 : figé juste au-delà de ½·k·δ² = E_nom, pas juste en deçà, sans xfail), nouveau `tests/serveur/test_pilote_source.py` (lent, serveur réel).

## Choix
- **Source absente** = instrument hors service à la préparation, **ou son afficheur éteint**. La consigne cite « gyro arrêté » à côté de « hors service » ; l'interrupteur de la fenêtre GYRO / COMPASS est pris pour celui du gyrocompas lui-même. C'est le seul moyen de faire disparaître une source en cours d'exercice : les pannes de l'instructeur ne sont pas encore faites. Cela s'écarte du § 6.5 (« le capteur mesure toujours ») pour le pilote : à confirmer par ETDEL.
- Alarme levée quand le mode cap est refusé ou quand le pilote repasse en manuel ; elle tombe quand la source en vigueur revient, ou qu'on en choisit une présente. Le passage refusé vers une source absente, pendant que la source actuelle est présente, ne lève pas d'alarme : la source reste la même.
- Le refus se fait au pas, de façon déterministe, et pas par une `erreur` réseau. L'accusé montre l'état prévu (manuel, `source_absente`).
- Libellé « HDG FAIL » : texte de l'appareil réel non vérifié dans la notice NAVIPILOT.
- Rejeu des sessions antérieures : un afficheur gyro éteint avec le pilote en AUTO donne maintenant HAND. Une telle session diverge, mais aucune n'est connue.

## Vérifications
- `pytest tests -q`, lents compris : 2 272 passés, 4 échecs attendus (roulis du KVLCC2, écarts de navires, feux du Côte d'Opale : domaines tiers), 0 échec. Fichiers touchés après le lancement, repassés : 840 passés.
- Serveur réel, session enregistrée (`test_pilote_source.py`) : AUTO sur le gyro, gyro éteint → `etat_pilote` en manuel avec `source_absente` ; AUTO redemandé → refusé (accusé : manuel, alarme) ; gyro rallumé → alarme tombée ; `rejouer --sans-trace-fine` : identique, code 0.
- Phileas sans écran contre le serveur (ports libres), pendant qu'un client passe le pilote en AUTO puis éteint et rallume le gyro : `pilote`, `navipilot`, `conning` : 0 « SCRIPT ERROR », connecté, erreurs = 0. `tout_en_un` (seule, elle est exclusive) : 0. Une première passe avait trouvé une erreur de syntaxe dans `appareil_fe700.gd`, que l'autre session était en train de modifier ; elle l'a corrigée depuis (11 h 25), passe propre ensuite.
- `--check-only` des trois scripts Godot modifiés : sans erreur.

## Ce qui reste (hors périmètre)
- `Pytheas/bibliotheque/cabines/exemple_materiel_etdel.toml` (et sa copie dans `dist/`) nomme `gps,loch,anemometre` et `gyro,ais` : la charger est maintenant refusé. À remplacer par `gps,loch,rd33` et `gyro,fa170`.
- `docs/20_instruments.md` § 6.5 et § 6.9 : écrire que le pilote perd une source dont l'afficheur est éteint (ou trancher autrement) ; ajouter le code `pilote:source` au § 6.10. Retirer la ligne « source absente » du À faire 0.31.0.
- Non vérifié : voyant HDG FAIL vu à l'écran et appui sur ACK (aucune capture, mode sans écran seulement).

## Références
### Documents utilisés
- `.claude/taches/serveur_suites_2.md`, `brief_corrections.md`, `journal/appareils_0_31_0.md`, `serveur_conformite.md`, `hydro_conformite.md`.
- `docs/20_instruments.md` § 6.5, § 6.8, § 6.9, § 6.10, À faire 0.31.0 ; `docs/10_physique.md` § 5.10 ; `docs/00_cadre.md` § 4.8.
### Documents utiles
- `pytheas/commun/PROTOCOLE_RESEAU.md` (`pilote`, `etat_pilote`, `acquitter`) ; `docs/recherches/j9a_pilote.md`.
