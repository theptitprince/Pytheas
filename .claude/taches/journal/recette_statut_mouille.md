<!-- ETDEL © 2026 — journal : statut du navire `mouille` de essai_radar_manoeuvre_porteur (28/11/2026) -->
# Statut du navire `mouille` (recette F1, observation 2)

Correction : `statut = "mouillage"` ajouté au navire `mouille` de `pytheas\banc_essais\scenarios\essai_radar_manoeuvre_porteur.toml`. Source : `STATUTS_TRAFIC` (`pytheas/commun/protocole.py` l. 285), `feux_navire.STATUTS` (mouillage : feux de mouillage et ponts, marque B, AIS 1), `docs/50_postes.md` § 9.3 ; `bibliotheque.py` l. 1698-1701 admet `statut` à un navire non joué.

Preuve : serveur de la copie `chantiers\recette` (ports 47980/47981), préparation puis `exercice lancer`, éclairage de nuit (message `eclairage`, 00:00 UTC), `declencher`, 60 s d'exercice, script `scratchpad\statut\preuve.py` (instructeur + cabine `conning`).
- Statut publié (état UDP) : mouille = `mouillage`, marque `B` (boule), feux 2144 (3 feux) ; croiseur et rattrape = `route`, feux 31 (5 feux) ; propre sans statut (navire joué).
- AIS (VDM reçus par la cabine, statut de navigation) : mouille 1 (« at anchor »), croiseur 0, rattrape 0, propre 0.
- Vitesses inchangées (mouille 0 ; croiseur 5,14 ; rattrape 3,09 m/s). Journal du serveur : stderr vide. Serveur arrêté par PID.

Non vérifié : noms des 3 feux du masque 2144 (comptés, pas décodés par nom) ; rendu en cabine.

## Références
Utilisés : `journal\recette_f1.md`, `docs\50_postes.md` § 9, `pytheas\commun\protocole.py`, `pytheas\serveur\feux_navire.py`, `pytheas\commun\nmea.py`.
Utiles : `PROTOCOLE_RESEAU.md`.
