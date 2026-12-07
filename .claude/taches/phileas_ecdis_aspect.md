<!-- ETDEL © 2026 — tâche : Phileas ECDIS, aspect corrigé d'après l'écran réel du VisionMaster FT -->
Tâche (agent interface), suite de `phileas_ecdis_carte.md`, même chantier `D:\CLAUDE_CODE\_SIMU\chantiers\ecdis_phileas`, même périmètre et mêmes règles. Tu tournes sans personne pour te répondre : ne pose aucune question, décide, note tes choix dans le rapport.

ETDEL juge l'écran « très loin » d'un VisionMaster FT. L'étape 1 avait pris l'aspect noir et vert du radar BridgeMaster E (PCBME) : c'est faux pour cet appareil. Corrige l'aspect d'après l'écran réel.

## Référence (à regarder, ne rien enregistrer ni recopier)
Photo officielle de Sperry, écran ECDIS large : https://www.sperrymarine.com/media/cp1bvscx/ibs2.png (écran de droite, 1280 × 720). Relevé par l'agent principal :
- **Thème** : fond de l'interface aubergine sombre (violet-brun, pas noir), panneaux un ton plus foncé ; champs de valeur en creux, fond quasi noir, filet gris ; **valeurs vertes**, libellés blancs ou gris clair, sources et unités en petit blanc ; boutons mauves en léger relief ; fenêtres flottantes (« Cursor », réglages) à barre de titre mauve avec ^ et X, déplaçables, contenu vert sur fond sombre.
- **Upper Toolbar** : deux lignes fines sur toute la largeur, au-dessus de la carte et du panneau gauche, pas de gros pavés. Ligne 1 : `HDG` valeur `°T` source (`GYR`) │ `STW` valeur `kn` source (`Log`) │ icônes d'outils │ `TM` │ type de carte `S-57 (m)` │ … │ à droite le mode (`ECDIS`). Ligne 2 : `COG` valeur `°T` `GPS` │ `SOG` valeur `kn` `GPS` │ `T VECT` `6.0 min` │ `N UP` │ `−` `1:150,000` `+` │ … L'emplacement des alertes et des routes reste vide (étapes suivantes).
- **Panneau CID à gauche** (écran large, UG 2-11), sur toute la hauteur sous le bandeau, environ 20 % de la largeur : onglets en haut (`Docking`, `Environment`… dans la photo) ; blocs libellé + champ vert : `Set`, `Drift` ; `Depth` valeur `m` et source `ECHO` ; graphe de l'historique de la profondeur avec la ligne `Safety Contour` et l'axe `History Time in Minutes` ; `Pitch` et `Roll` avec silhouettes du navire ; `Position` lat/lon et source `GPS` ; `System Date`, `System Time` (UTC), `Time Zone Offset`.
- **Carte** : barre d'échelle verticale à gauche de la carte, libellé blanc (« 10 NM ») ; mention `Overscale (x1.5)` orange en haut à droite de la carte ; cibles et route : étapes suivantes.

## Référence principale : la notice d'ETDEL, avec ses figures (prime sur la photo)
`D:\CLAUDE_CODE\_SIMU\docs\recherches\ecdis_visionmaster_ft_e_ug_65934012.pdf` (*VisionMaster FT ECDIS-E User Guide* 65934012 rév. B, 425 p.). Pour en voir une page ou un détail agrandi (outil temporaire de l'agent principal, rien à installer) :
`C:\Users\Etienne\AppData\Local\Temp\claude\f0c2c333a911f3fa\77df5589-bb44-4c5c-b68f-eace34ca1a26\scratchpad\pdfenv\Scripts\python.exe -I C:\Users\Etienne\AppData\Local\Temp\claude\f0c2c333a911f3fa\77df5589-bb44-4c5c-b68f-eace34ca1a26\scratchpad\recadrer.py <pdf> <sortie.png> <page PDF> <x0> <y0> <x1> <y1> [échelle]` (fractions de la page ; sortie dans ce scratchpad, jamais dans le projet). Pages PDF utiles : 31 (UG 2-7, **écran complet** : CID gauche, Upper Toolbar, Lower Toolbar, Main Menu), 33-34 (2-9, 2-10 : fonctions des bandeaux), 37 (popups), 56-57 (3-12 : Sensor Data Display), 64 (échelle), 385-393 (ch. 12 : CID, Docking, pages Default, Environment, Sea). Relevé par l'agent principal sur la page 31 :
- **CID gauche, page `Default`** : onglets `Default`, `Docking`, `Environment`, `Route`, `Sea & PSP` ; `HDG` valeur + source, règle de cap graduée défilante à index vert ; `STW` valeur + flèche ; `POS` lat, lon, source, qualité (`Differential`) ; `COG` valeur + source + règle ; `SOG` : `Bow P/S`, `CCRP P/S`, `CCRP F/A`, `Stern P/S` avec flèches de sens, source ; en bas date, heure UTC, décalage `+0`. Page `Docking` : UG 12-2 (HDG et règle, `COG (CCRP)`, `ROT` °/min et `Steady`/sens avec échelle 30-0-30, SOG Data).
- **Upper Toolbar**, au-dessus de la carte seulement (le CID monte jusqu'en haut) : blocs `HDG`/`COG` et `STW`/`SOG` (valeur verte, °T ou kn, source), icônes, `T Vector 6.0 min`, `S-57 - Metres`, `No Route Loaded`, `N UP`, `TM`, `◄ 1:90,000 A ►`, `Chart Dangers` / `Standard Chart Display`, cases d'alerte à droite ; **sans le logo** Sperry à l'extrême droite (règle : sans logo).
- **Lower Toolbar** : deux rangées de petits boutons mauves (Posn, Curs, Display Base, Rings Off, ERBL 1, ERBL 2, Centre, Max, STD, Profiles, CID, Query, Help…) ; position et date-heure à gauche.
- **Main Menu** en bas à droite : grille à deux colonnes (Targets, Alerts, Routes, Sensors, NAV Tools, Charts, System, Brilliance, Help), le sous-menu choisi en liste au-dessus avec son titre.
- Ne dessine que les boutons des fonctions de cette étape (CURS, POSN, Display Base, Display Chart, Rings si tu les fais, Centre, Max, STD, CID, Brilliance ; menu : Charts, NAV Tools, Brilliance) ; les autres sont absents, pas grisés.

## Ce qui est voulu
1. Thème VisionMaster ci-dessus pour tout l'écran (bandeaux, panneau, menu, fenêtres, Lower Toolbar) ; palettes Dusk et Night assombrissent l'interface comme la carte.
2. Upper Toolbar en deux lignes, contenu ci-dessus, clics inchangés (HDG/STW et COG/SOG : eau/fond ; T VECT : durée ; N UP/C UP ; − + et échelle, `A` en automatique).
3. **Panneau CID gauche** avec deux onglets pour cette étape, mesures seules, instrument absent ou hors service : tirets :
   - `Docking` : HDG, COG, ROT, vitesses transversales avant et arrière, longitudinale, SOG (UG 3-61) ; reprend ce que montrait le panneau M de l'ECDIS provisoire (le prédicteur se règle dans NAV Tools → Display Settings) ;
   - `Environment` : vent vrai et relatif de l'anémomètre (reprend le répétiteur d'anémomètre de l'ECDIS provisoire), `Depth` + source et graphe de l'historique avec la ligne de l'isobathe de sécurité, `Pitch`/`Roll` du clinomètre.
   - En bas du panneau, toujours : `Position` + source, `System Date`, `System Time` UTC.
   - Pas de `Set`/`Drift` (calcul non fait), pas d'image de caméra.
4. Fenêtres flottantes au style VisionMaster : `Cursor` (lecture du curseur, ouverte par `CURS`), Chart Settings, Display Settings, Day Night Modes ; déplaçables, ^ et X.
5. Lower Toolbar, menu de droite, carte, navire : inchangés hors thème.
6. Note dans `docs`? Non : le rapport suffit, l'agent principal met la note à jour.

## Vérification
Comme `phileas_ecdis_carte.md` (import, serveur réel, 0 « SCRIPT ERROR », images par seconde, poste instructeur inchangé). Captures dans `D:\CLAUDE_CODE\_SIMU\captures\ecdis\` en remplacement des anciennes (les périmées à la Corbeille, pas de suppression définitive) : vue d'ensemble Day Bright à 1 600 × 900, onglet Docking, onglet Environment, fenêtre Cursor ouverte, Chart Settings, Dusk, Night ; compare-les à la photo de référence, dis ce qui reste différent et corrige.

## Rapport
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_ecdis_aspect.md`, rendu aussi en réponse, court : fichiers, choix, couleurs retenues et leur méthode (`# ESTIME` : mesurées sur la photo), vérifications, écarts restants, ce qu'ETDEL doit essayer.
