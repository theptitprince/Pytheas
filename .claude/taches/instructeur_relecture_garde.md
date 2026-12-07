<!-- ETDEL © 2026 — tâche : suites de la relecture de chantier/defauts_instructeur (Phileas 6e57c04) -->
Tu tournes sans personne pour te répondre. Écriture permise : la copie Phileas `D:\CLAUDE_CODE\_SIMU\chantiers\defauts_instructeur_phileas` (branche `chantier/defauts_instructeur`), fichier `instructeur/instructeur.gd` seulement ; ton rapport `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\instructeur_relecture_garde.md` ; ton scratchpad. Pas de commit (l'orchestrateur relit et commite). Compte rendu court.

Lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, `docs\50_postes.md` § 10.2, le rapport `journal\instructeur_clic_echap_liste.md` (ce qui a été changé) et la méthode des pilotes `--script` de `journal\trafic_controle.md`.

## À corriger, au plus petit, rien d'autre
1. **Accès sur null** : `_navires_prenables()` (vers l. 1362) et `_deposer_navire()` (vers l. 1415) lisent `dernier_etat.navires` / `dernier_etat.navire()` sans garde ; `dernier_etat` ne vaut quelque chose qu'au premier message `etat` (vers l. 1125). Exercice lancé, souris bougée ou clic carte avant le premier `etat` : « Invalid access on null ». Garde `dernier_etat != null` (sans état : rien à prendre, rien à déposer).
2. **Textes d'aide faux** : l'en-tête (vers l. 29) et l'aide (vers l. 2049, 2052, 2056) disent « clic gauche sur la carte : déplace le navire choisi ». Comportement réel : le clic choisit, le glissé déplace (cap et vitesse gardés). Mets les textes d'accord, dans le style existant.
3. **Vitesse envoyée au glissé** : le glissé en exercice envoie `etat.u`. Le serveur (`pytheas/serveur/salle.py` l. 871-872 de `D:\CLAUDE_CODE\_SIMU\chantiers\defauts_instructeur`) refuse toute vitesse hors de [0, 30 nœuds] (« vitesse de 0 à 30 nœuds attendue ») : un navire qui cule ne peut donc pas être glissé. Envoie la vitesse bornée à [0, 30 nœuds] (lis la borne du protocole ou du code existant s'il la donne, sinon une constante nommée avec sa source `salle.py VITESSE_DEPLACEMENT_MAX`). La dérive v n'est pas transmise (le message n'a qu'une vitesse en avant) : ne change pas le protocole, dis-le au rapport.

## Contrôles
- Lancement headless sans SCRIPT ERROR ni erreur de parse.
- Pilote `--script` (scratchpad, ports 47976/47977, `--enregistrements`, `APPDATA`, `LOCALAPPDATA` au scratchpad, fenêtre hors écran `--position -6000,-6000 --audio-driver Dummy`, serveur depuis la copie Pytheas par `.venv\Scripts\python.exe -m pytheas.serveur …`, jamais `python` nu, zone `essai`) :
  a. avant/après le correctif 1 : mouvement et clic carte simulés en exercice avant le premier `etat` → plus d'erreur ;
  b. avant/après le correctif 3 : navire en marche arrière (u < 0), glissé → avant : refus serveur (journal, motif) ; après : déplacé, vitesse 0.
- Un seul Godot à la fois ; arrête tout ce que tu lances, par PID, et note-les.

## Rapport
Fichiers et lignes, preuve avant/après, non vérifié ; puis Références.
