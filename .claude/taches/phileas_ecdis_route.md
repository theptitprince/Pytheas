<!-- ETDEL © 2026 — tâche : Phileas ECDIS, étape 3 (préparation et suivi de la route) -->
Tâche (agent interface), suite de `phileas_ecdis_carte.md`, `phileas_ecdis_aspect.md` et `phileas_ecdis_cibles.md` : même chantier `D:\CLAUDE_CODE\_SIMU\chantiers\ecdis_phileas` (branche `chantier/ecdis`, étape 2 commitée en 735eb71), même périmètre, mêmes règles. Tu tournes sans personne pour te répondre : ne pose aucune question, décide, note tes choix dans le rapport, chaque question nouvelle avec son défaut.

**Étape 3 (ordre validé par ETDEL le 14/11/2026) : préparation de la route et son suivi.** Le contrôle de la route (Check Route, Dangers, Critical Points, Safety Checking) et toutes les alertes (écart de route, approche du point tournant, fin de route) sont l'étape 4 : rien de cela maintenant.

## À lire d'abord
- Tes rapports précédents (`.claude/taches/journal/phileas_ecdis_*.md`) ; `docs/20_instruments.md` § 6.7 ; `docs/00_cadre.md` § 2 principe 2 (l'ECDIS calcule lui-même ce que calcule l'appareil réel, sur ce qu'il reçoit, jamais sur la vérité).
- Notice d'ETDEL `docs/recherches/ecdis_visionmaster_ft_e_ug_65934012.pdf`, ch. 8 Routes, PDF p. 281 à 329 (UG 8-1 à 8-49 ; PDF = UG + 280) : création (8-5 à 8-8), Edit Route avec ses onglets Route et Waypoints (8-9 à 8-19), Route Editor Table (8-26 à 8-29), Monitor Route (8-30 à 8-36), ETA Calculator, Route ETA, Required Speed, Route Status (8-39 à 8-43), Route Display Settings (8-49) ; ch. 12 : page CID `Route` (UG 12-8, PDF 392), fenêtres `Bearing to Wheelover` et `Steering Mode & Route Info` (UG 12-1 à 12-3) ; Upper Toolbar : `No Route Loaded` / `Route MON: <nom>` (UG 2-7, PDF 31). Vois les figures avec `recadrer.py` (tâche `phileas_ecdis_aspect.md`).

## Ce qui est voulu
1. **Création et édition** (menu Routes) : nouvelle route, points posés au clic sur la carte ; déplacer, insérer, supprimer un point ; rayon de giration par point ; saisie des positions en WGS84, degrés et minutes décimales. Fenêtre **Edit Route** aux onglets de la notice : Route (nom, limites par défaut des branches : écart latéral XTD bâbord et tribord, vitesse prévue) et Waypoints (par point : nom, lat, lon, rayon, XTD, vitesse ; par branche : route loxodromique, distance) ; **Route Editor Table** si la notice la distingue d'Edit Route.
2. **Dessin de la route** (S-52 / CEI 62288, couleurs de la notice) : branches, points et numéros, arcs de giration et points tournants (wheel-over) d'après le rayon, couloir XTD ; route surveillée et route en cours d'édition distinguées comme dans la notice ; Route Display Settings (ce qui s'affiche : numéros, couloirs, wheel-over…).
3. **Garde des routes** : sur le poste, `user://routes/<nom>.rtz`, au format **RTZ** de la CEI 61174 (XML, celui des ECDIS réels ; lis la structure dans la norme ou une source ouverte, cite-la ; sans téléchargement : si tu ne trouves pas la structure dans ce qui est sur le disque, prends un format JSON simple et dis-le) ; liste des routes, ouvrir, enregistrer, enregistrer sous, supprimer (Corbeille ou confirmation). Import et export vers un autre dossier : seulement si le format est RTZ.
4. **Suivi** (Monitor Route) : choix de la route surveillée et du point vers lequel on fait route ; passage automatique au point suivant au point tournant (règle de la notice) ; **Upper Toolbar** `Route MON: <nom>` ; **page CID `Route`** (UG 12-8 : nom, état Idle/Sailing/Approaching/Turning/Ending/Finished, Leg Bearing, To, Cross Track Distance avec barre, DWOL, TWOL, WPT ETA, BTW, Next WPT, Overall TWOL, Final ETA, HDG, ROT, Position, date-heure) ; fenêtres CID `Bearing to Wheelover` et `Steering Mode & Route Info`. Tous ces calculs dans des fonctions pures sur les mesures (position GPS, SOG, COG), avec un petit contrôle par assertions (XTD gauche/droite, passage au point suivant, ETA). Sans GPS : tirets.
5. **ETA Calculator, Route ETA, Required Speed** : seulement s'ils tiennent en une fenêtre simple chacun ; sinon note-les en écart.
6. **Hors de cette étape** : Check Route, Dangers, Critical Points, Safety Checking, alertes et leur indicateur, routes temporaires, Dual node, envoi de la route au pilote automatique (track control) ou au serveur. La route reste propre à cette fenêtre ECDIS.

## Périmètre d'écriture
`poste/ecdis/` ; `socle/` seulement si un calcul doit servir ailleurs (dis-le). Rien dans Pytheas, `docs/`, la vue 3D, le chantier radar.

## Vérification
- Import Godot sans erreur ; Phileas en rôle `ecdis` sur un serveur réel (scénario de base, puis ton scénario de trafic temporaire hors du projet), 0 « SCRIPT ERROR », images par seconde avec une route de 20 points surveillée.
- Contrôle chiffré : une route de 3 ou 4 points dans la zone d'essai, navire mené dessus (barre par le protocole comme dans tes essais précédents, ou scénario de départ posé sur la route) : XTD, BTW, DWOL et ETA comparés à un calcul fait à la main ; passage au point suivant vu à l'écran.
- Route enregistrée, rechargée après relance de Phileas, identique.
- Captures dans `D:\CLAUDE_CODE\_SIMU\captures\ecdis\` : route en édition, Edit Route (deux onglets), route surveillée avec couloir et wheel-over, page CID Route, Bearing to Wheelover, Steering Mode & Route Info ; compare-les aux figures de la notice, dis ce qui reste différent et corrige.

## Règles
En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; libellés à bord en anglais, ceux de la notice ; aucune mention de l'outil de développement ; aucun commit ; aucun téléchargement.

## Rapport
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_ecdis_route.md`, rendu aussi en réponse, court : fichiers ; choix et leurs sources (UG c-p) ; vérifications (images par seconde, écarts chiffrés) ; écarts avec la notice ; questions avec leur défaut ; ce qu'ETDEL doit essayer ; références.
