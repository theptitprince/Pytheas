<!-- ETDEL © 2026 — tâche : deux émetteurs X et S, accord (TUNE, AFC), anneau d'échos autour du navire (J20, 0.39.0) -->
Tâche (agent capteurs) : deux émetteurs-récepteurs par navire, bande X et bande S, dont le serveur ne calcule que celui choisi par l'écran ; accord du récepteur (TUNE, AFC/MAN) ; suppression de l'anneau d'échos autour du navire. Tu tournes sans personne pour te répondre : ne pose aucune question, décide, note tes choix et toute question nouvelle avec son défaut dans le rapport.

## À lire d'abord
- Tes rapports `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\radar_provisoire.md` et `radar_fouillis.md` ; le code du chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar\pytheas\serveur\capteurs\radar\`.
- `docs/20_instruments.md` § 6.3, « À faire » 0.39.0 (deux émetteurs, TUNE et AFC) et questions ouvertes 11, 15, 16 et 29 ; `docs/recherches/radar_bridgemaster_e.md`.
- Notice BridgeMaster E, texte extrait : `C:\Users\Etienne\AppData\Local\Temp\claude\86682f06058053d9\44e8a65f-cd59-4c5c-b2d5-d7ca0abb6027\scratchpad\ug.txt` (UG 3.16 TUNE et AFC ; interswitch TX A / TX B).
- `pytheas/commun/protocole.py` (message `radar`), `pytheas/serveur/reseau.py` (gestionnaire `_radar`), `pytheas/commun/PROTOCOLE_RESEAU.md` (§ 5 `radar`, § 7 vidéo).

## Ce qui est voulu
1. **Émetteurs du navire.** Section facultative `[[radars]]` de navire.toml, lue par le serveur : `bande` (« X » ou « S »), `x`, `y` (m, repère navire, depuis O), `hauteur` (m au-dessus de la flottaison au repos), `antenne` (nom d'une antenne connue d'`antenne.py`). Le premier est TX A, le second TX B. Sans section : X puis S, aux positions et hauteurs `# ESTIME` (méthode notée ; X comme aujourd'hui, S plus bas, au mât, d'après la disposition d'un navire comparable cité). Aucune fiche n'est modifiée (les fiches sont à l'agent navires).
2. **Antenne et émetteur en bande S** à la manière de la FAR-2127 en bande X : fréquence, puissance, ouvertures, gain, vitesse de rotation, durées d'impulsion et PRF tirées d'une documentation constructeur citée (par exemple Furuno FAR-21x7 S ou Sperry BridgeMaster E en S) ; pertes calées sur MSC.192(79) tableau 2 comme en X. En S : fouillis de mer du modèle NRL en bande S, atténuation et écho de pluie ITU-R P.838-3 à 3 GHz, SER des cibles selon la bande si la source les distingue.
3. **Choix de l'émetteur.** Champ `emetteur` du message `radar` (entier : 0 = TX A, 1 = TX B ; null : inchangé). Le serveur ne calcule que l'émetteur choisi ; à la bascule, l'autre s'arrête, le nouveau part en émission avec l'échelle et l'impulsion en cours. Octet 6 de la vidéo (« radar ») = numéro de l'émetteur.
4. **Accord du récepteur** (UG 3.16). Champs `afc` (booléen) et `accord` (nombre de 0 à 1, position de la commande manuelle) dans le message `radar`. Le serveur calcule la perte de désaccord (écart entre l'accord et la fréquence du magnétron, avec une dérive du magnétron à la chauffe si une source la chiffre, sinon nulle) et l'applique aux échos ; en AFC, accord parfait après le temps de réponse sourcé (ou `# ESTIME`). Octet 7 de la vidéo (réservé aujourd'hui) = indicateur d'accord, 0 à 255, pour la barre TUNE de l'écran (loi notée). La version du format reste 1 ; le tableau de `video.py` et `PROTOCOLE_RESEAU.md` § 7 sont mis à jour.
5. **Anneau d'échos autour du navire** vers 1 à 1,5 NM (franges du trajet réfléchi sur la mer, visibles sur `D:\CLAUDE_CODE\_SIMU\captures\radar\phileas\decentre_graduations.png`, par mer belle). Trouver la cause dans le code et la corriger par une loi publiée (par exemple facteur de rugosité de la réflexion cohérente, Ament ou Miller-Brown, et divergence à la courbure), jamais à l'œil. Un vrai radar ne montre pas d'anneau net.
6. **Protocole.** Tu es autorisé, pour cette tâche seulement, à modifier `pytheas/commun/protocole.py` (schéma du message `radar` : `emetteur`, `afc`, `accord`, ajoutés à `_au_moins_un`), `pytheas/serveur/reseau.py` (gestionnaire `_radar`) et `pytheas/commun/PROTOCOLE_RESEAU.md`. Rien d'autre dans `commun/`.

## Contrôles chiffrés (résultats dans le rapport)
- Bande X, TX A, accord parfait, vent et pluie nuls : vidéo identique au bit près à celle d'avant la tâche, sauf l'anneau supprimé (écart montré et expliqué).
- Bande S : portées de détection des cibles de MSC.192(79) tableau 2 en S ; fouillis de mer et pluie en S plus faibles qu'en X, rapport chiffré et comparé à la source.
- Bascule TX A → TX B → TX A par le message `radar` : un seul émetteur calculé (coût d'un tour inchangé), délai de la bascule.
- Accord : perte en fonction du désaccord (courbe), AFC qui revient à l'accord parfait, indicateur de l'octet 7.
- Anneau : profil de la vidéo à 0,5 à 2 NM par mer belle et par 20 nœuds de vent, avant et après.
- Déterminisme au bit près ; essais du protocole (message valide, champs invalides refusés).
- Images PPI reconstruites, X et S, dans `D:\CLAUDE_CODE\_SIMU\captures\radar\`.

## Périmètre d'écriture
Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar` (branche `chantier/radar`) : `pytheas/serveur/capteurs/radar/`, et, pour le seul message `radar`, les trois fichiers du point 6. Ni fiches navire, ni Phileas, ni `docs/`, ni `pyproject.toml`. L'agent interface travaille en même temps dans Phileas : n'y touche pas.

## Règles
En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; toute valeur sourcée ou `# ESTIME` avec sa méthode ; aucune mention de l'outil de développement ; serveurs d'essai sur ports libres, arrêtés par leur PID seulement ; aucun commit ; lecture de pages web permise, aucun fichier téléchargé dans `_SIMU`.

## Rapport
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\radar_bandes.md`, rendu aussi en réponse, court : fichiers ; antenne S et sources ; loi de l'accord ; cause et correction de l'anneau ; résultats des contrôles ; changements du protocole (pour l'agent interface) ; questions avec leur défaut.
