<!-- ETDEL © 2026 — tâche : fouillis de mer et de pluie dans la vidéo radar du serveur (J20, 0.39.0) -->
Tâche (agent capteurs) : fouillis de mer et de pluie dans la vidéo brute du radar, pour que les anti-clutter mer et pluie de Phileas Radar aient de quoi agir. Tu tournes sans personne pour te répondre : ne pose aucune question, décide, note tes choix et toute question nouvelle avec son défaut dans le rapport.

## À lire d'abord
- Ton rapport précédent `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\radar_provisoire.md` et le code du chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar\pytheas\serveur\capteurs\radar\`.
- `docs/20_instruments.md` § 6.3 ; `docs/recherches/ressources_libres.md` § 9.2 et § 9.5 (modèle NRL) ; `docs/recherches/bridge_command.md` point s (ce qui est mieux chez nous).
- Environnement : `pytheas/commun/types.py` (`ReglagesEnvironnement`, vent, `pluie` de 0 à 1), `pytheas/serveur/monde.py` (`environnement_effectif`).

## Ce qui est voulu
1. **Fouillis de mer** : réflectivité de la mer du modèle du NRL (Gregers-Hansen et Mital, 2012), selon l'angle de rasance vu de l'antenne, la bande X et l'état de mer ; état de mer tiré du vent vrai local au navire (tableau publié vent → état de mer, cité ; `# ESTIME` si la correspondance n'est pas publiée), sans houle réglable (0.33.0) ; dépendance au gisement par rapport au vent (au vent plus fort que sous le vent) si une source la chiffre, sinon question avec défaut ; statistique d'amplitude publiée (K ou Weibull) tirée du générateur de chaque tour (§ 4.8) ; masqué derrière la terre comme le reste.
2. **Pluie** : atténuation sur le trajet et écho de volume, selon l'intensité de pluie de l'environnement (`pluie` 0 à 1 → mm/h, correspondance `# ESTIME` notée), lois publiées (ITU-R P.838 pour l'atténuation en bande X, Z = 200 R^1,6 de Marshall-Palmer pour la réflectivité) ; zone de pluie = tout le champ tant que l'environnement n'a pas de zones de pluie.
3. Vent et pluie lus dans l'instantané déposé par le thread physique (ajout de quelques nombres, coût du rappel inchangé à la mesure près).
4. Rien côté client : la vidéo reste brute, le STC et le FTC sont dans Phileas Radar.

## Contrôles chiffrés (résultats dans le rapport)
- Vent nul et pluie nulle : vidéo identique au bit près à celle d'avant cette tâche.
- Niveau du fouillis de mer à 1, 2 et 4 NM pour les états de mer 2, 4 et 6, comparé aux valeurs publiées du modèle NRL (bande X, polarisation horizontale) à ±2 dB.
- Portée au-delà de laquelle le fouillis passe sous le bruit, comparée à l'ordre de grandeur publié pour un radar de passerelle en bande X (source).
- Atténuation de pluie à 4 et 16 mm/h sur 10 NM aller-retour, comparée à l'ITU-R P.838.
- Déterminisme au bit près ; coût d'un tour à 3, 6 et 12 NM, avant et après.
- Images PPI reconstruites, vent de 20 et 35 nœuds, pluie forte, dans `D:\CLAUDE_CODE\_SIMU\captures\radar\`.

## Périmètre d'écriture
Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar` (branche `chantier/radar`) : `pytheas/serveur/capteurs/radar/` seulement. Ni `pytheas/commun/`, ni `salle.py`, ni `reseau.py`, ni `__main__.py`, ni Phileas, ni `docs/`, ni `pyproject.toml`. L'agent interface travaille en même temps dans Phileas : n'y touche pas.

## Règles
En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; toute valeur sourcée ou `# ESTIME` avec sa méthode ; aucune mention de l'outil de développement ; serveurs d'essai sur ports libres, arrêtés par leur PID seulement ; aucun commit ; aucun téléchargement.

## Rapport
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\radar_fouillis.md`, rendu aussi en réponse, court : fichiers ; lois et sources ; correspondances `# ESTIME` ; résultats des contrôles ; coût ; questions avec leur défaut.
