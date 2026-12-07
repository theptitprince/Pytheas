<!-- ETDEL © 2026 — rapport L5 : portes d'écluse, essai réel et rejeu (27/11/2026, agent validation) -->
# L5 — essai réel et rejeu des portes d'écluse (aucun fichier suivi modifié, aucun commit)

## Montage
- Serveur : `chantiers\portes` (Pytheas `chantier/portes` 065b23f), interpréteur `Pytheas\.venv` par `-m`, `PYTHONPATH` = la copie (`pytheas.__file__` vérifié). Zone `manche` : copie de `Pytheas\monde\manche` dans `chantiers\portes\monde\manche` (`monde` y était un vrai dossier, non un lien). Dans la copie seulement : `"cabine": true` sur HBF-PORTE-0001, taille et SHA-256 de `plans_eau.json` corrigés dans `manifeste.json`.
- Scénario copié hors git (scratchpad) d'après `manche_eflexer_maquette` : E-Flexer à 140 m de l'axe de HBF-PORTE-0001, côté mer, cap grille 67,25° (normale de la porte), vitesse nulle ; marée Le Havre, PM à t = 0 (portes toutes ouvertes). Ports 47310/47311, enregistrements dans le scratchpad.
- Poste instructeur : copie de `portes_phileas` (345f48e) dans le scratchpad, avec une séquence d'essai ajoutée à cette copie (centrage de la carte sur la porte, coche et décoche de la case, capture). Cabines : Phileas de la même copie. Fenêtres hors écran (`--position 6000,3000`), `--rendu compatibilite`.

## Essai 1 — poste instructeur réel (OK)
- Panneau du poste relié au serveur : la séquence coche la vraie case « Porte_HBF-PORTE-0001 » (`button_pressed = true`, signal `toggled` du panneau) : message `portes_forcees` id 1 envoyé par le panneau, puis décochée : id 2 `[]`. Ce n'est donc pas un message de substitution ; seul le clic souris n'est pas passé.
- `captures\maree_portes\05_forcage_reel.png` : porte rouge, marque de forçage (âme blanche et disque blanc) ; `06_levee_reelle.png` : verte. Marée haute (PM 10:00, 10:04 UTC, 7,94 m). Bilan du poste : connecté, 228 états, 0 erreur.

## Essai 2 — protocole, client TCP Python (OK)
- Départ : 10 portes ouvertes, aucune `forcee`, `monde.portes_fermees` absent.
- Forçage `["HBF-PORTE-0001"]` (accusé id 1) : `champs.portes` HBF-PORTE-0001 `ouverte: false`, `forcee: true` (pas 1457) ; `monde.portes_fermees = ["HBF-PORTE-0001"]` (UDP, pas 1471) ; aucune autre porte forcée.
- Id inconnu `["HBF-PORTE-9999"]` : `erreur` id 2 « porte(s) inconnue(s) : HBF-PORTE-9999 », forçage précédent inchangé (`forcee` toujours vrai, `portes_fermees` inchangé).
- Jeu mêlé `["HBF-PORTE-0001","HBF-PORTE-0002","HBF-PORTE-0009"]` : `erreur` id 3 « porte(s) inconnue(s) : HBF-PORTE-0009 » ; le jeu plein-valide suivant `[]` lève tout. HBF-PORTE-0002 n'a jamais été forcée (rien appliqué).
- Levée `[]` (accusé id 4) : `ouverte: true`, `forcee` absent, `portes_fermees` absent (pas 1666 et 1681). Délai de visibilité : ≤ 15 pas de décalage entre `champs` et `monde` (périodes de publication différentes).

## Essai 3 — contact réel (OK)
Navire placé par `deplacer` (E-Flexer, milieu à 115 m de l'axe, cap sur la porte), HBF-PORTE-0001 forcée fermée.
- Vitesse de départ 0,3 m/s : la vitesse à l'approche tombe à 0,267 m/s (résistance), contact vers d(O) = 107,6 m, u passe à 0,076 puis −0,118 m/s (repoussé), jamais figé, pas de v ni de divergence.
- Vitesse de départ 0,5 m/s : vitesse à l'approche 0,465 m/s, figé au pas 32010, `fige = {cause: "ouvrage", objet: "Écluse François Ier, porte aval"}`, u = v = 0, position fixe (d(O) = 107,7 m). La levée du forçage ne libère pas le navire (règle du figeage : libération par l'instructeur), comme pour un quai.
- Écart de consigne : les vitesses du contact sont 0,27 et 0,47 m/s, non 0,3 et 0,5 (la vitesse initiale décroît sur 10 à 20 s d'approche) ; les deux restent de part et d'autre de 0,4 m/s.

## Essai 4 — rejeu (OK avec un correctif local, un défaut trouvé)
- **Défaut de `pytheas/outils/rejouer.py` (`chantier/portes`)** : `_lire_journal` valide chaque ligne par genre ; le genre `portes` (ajouté à `GENRES_JOURNAL` et rejoué à la ligne 595) n'a pas de branche de lecture et tombe dans le dernier `else` (`entree["reglages"]`). Toute session qui contient une ligne `portes` est refusée : « rejeu impossible : … ligne 2 mal formée ('reglages') ». Correctif proposé (non appliqué, hors périmètre) : avant `elif entree["genre"] == "zones":` ajouter `elif entree["genre"] == "portes": corps = ("", {"forcees": list(entree["forcees"])})` (valider `forcees` en tableau de chaînes).
- Avec ce seul correctif dans une copie du module (scratchpad, effacée), session de l'essai (14 lignes `portes` : 7 forçages et 7 levées, 2 déplacements, ordres initiaux) : « IDENTIQUE au bit près : 691 lignes de trace comparées, écart nul (empreintes des états comprises) », 34 464 pas (689,3 s) en 94,9 s. Le contact (0,3 puis 0,5 m/s, figeage « ouvrage ») est dans la session.
- Session fermée proprement (message `exercice arreter`) avant le rejeu.

## Essai 5 — cabines Phileas (OK)
Phileas de la copie, `--role conning --navire propre` : bilan connecté, 450 états, zone et navires reçus, 0 erreur. `--role vue_conning` (fenêtre qui reçoit `monde`) pendant un forçage de 10 s : 890 états, 0 erreur. Le client Python cabine `vue3d` reçoit `monde.portes_fermees` (essai 2). Le conning sans les fenêtres de vue ne reçoit pas `monde` ; seul `vue_conning` le fait.

## Pas fait / à noter
- Clic réel à la souris sur la case : non (fenêtre hors écran) ; case actionnée par script dans le poste (signal `toggled`).
- Premier lancement du poste sans scène : lancé en cabine tout-en-un par erreur (le projet ouvre la scène cabine par défaut, l'instructeur demande `res://instructeur/instructeur.tscn`) ; arrêté par PID.
- L'avertissement « balisage … sans cote ni support à modèle » de la vue 3D (zone Antifer) n'a aucun lien avec les portes.
- Épaisseur et pivot du navire pincé : non essayés (traités en L3).

## Nettoyage
Serveur (PID 27032 et 9572) arrêté, Godot sortis d'eux-mêmes (`--quitter-apres`) ou arrêtés par PID ; copie du monde, scénarios copiés, copie Phileas et session du scratchpad effacés ; `git status` vide dans `chantiers\portes` et `chantiers\portes_phileas` ; captures conservées (05 et 06).

## Références
Utilisés : `.claude\taches\portes_ecluse_forcage.md` ; rapports L1 à L4 ; `journal\essai_maree_portes.md` ; `pytheas\commun\PROTOCOLE_RESEAU.md` (`environnement`, `champs`, `monde`, `deplacer`, `exercice`) ; `pytheas\outils\rejouer.py`.
Utiles : `docs\10_physique.md` § 5.8, § 5.10 ; `docs\00_cadre.md` § 4.8.

## Correctif
`rejouer.py` : branche `portes` dans `_lire_journal` (`forcees` = tableau de chaînes, sinon « mal formée »), menant au `regler_portes` déjà rejoué ; commit  sur `chantier/portes`.
Preuves : test `test_journal_portes_lu_et_mal_forme_refuse` (forçage puis levée lus par `_lire_journal` et redéposés ; `forcees` = 3 refusé) ; pas de test de bout en bout ajouté (la fixture de `test_sessions.py` n'a pas de monde à portes).
`pytest -m "not lent"` : 2483 passed, 81 skipped, 3 xfailed ; `tests/serveur/test_sessions.py` : 8 passed.

## Correctif
`rejouer.py` : branche `portes` dans `_lire_journal` (`forcees` = tableau de chaînes, sinon « mal formée »), menant au `regler_portes` déjà rejoué ; commit d3dfc78 sur `chantier/portes`.
Preuves : test `test_journal_portes_lu_et_mal_forme_refuse` (forçage puis levée lus par `_lire_journal` et redéposés ; `forcees` = 3 refusé), non versionné (tests ignorés par git) ; pas de test de bout en bout ajouté (la fixture de `test_sessions.py` n'a pas de monde à portes).
`pytest -m "not lent"` : 2483 passed, 81 skipped, 3 xfailed ; `tests/serveur/test_sessions.py` : 8 passed.
