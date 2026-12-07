Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_recette` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_recette.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, règle 10). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, en lecture seule. Lis dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` les comptes rendus `rendu3d_panoramas_urbanisme.md`, `monde_bati_niveaux.md`, `monde_urbanisme_visible_le_havre.md`, `monde_modeles_horizon.md` et `monde_toits_pointes.md`, puis la question 36 de `docs/30_monde.md`.

## Demande d'ETDEL (19/11/2026)
« Refaire une passe complète depuis Google Earth sur ce qu'on doit voir. » Et : relever les bâtiments de bord d'eau qui mériteraient leur propre modèle.

## Règle Google Earth
On le **regarde**, dans le navigateur intégré (`mcp__Claude_Browser__*`, earth.google.com, vue 3D). On ne le capture jamais : aucune image de Google Earth enregistrée, copiée dans un fichier ou envoyée ailleurs. Rien n'est décalqué, ni mesuré pour être reporté tel quel, ni utilisé comme texture. Ce que tu en tires s'écrit en mots, et les valeurs du monde restent celles des sources ouvertes (BD TOPO, LiDAR HD, OSM). Aucun compte, aucune connexion. Si une bannière de consentement s'affiche, refuse le non essentiel.

## Secteur
Plusieurs agents font cette passe en même temps, un par secteur. Le tien est donné dans ta consigne de lancement ; ne sors pas de ton secteur. Le navigateur intégré est partagé : ouvre ton propre onglet (`tabs_create`), travaille avec son `tabId` seulement et ferme-le à la fin.

## But
1. **Comparer chaque point de vue.** Choisis dans ton secteur trois à six points de l'eau navigable d'où l'on voit l'urbanisme. Regarde Google Earth en 3D en chacun, au même cap et à la hauteur de la passerelle (25 m environ). Compare avec notre monde au même point :
   - les panoramas de `D:\CLAUDE_CODE\_SIMU\captures\monde_urbanisme_panoramas\`, s'ils y sont déjà ;
   - sinon, ton propre rendu du monde produit (`build/monde`), sans fenêtre, par Blender en arrière-plan (`outils/monde_3d/bati_enrichi_blender.py` montre comment ; Blender dans `D:\CLAUDE_CODE\_SIMU\outils\blender`), sorti dans ton scratchpad.

   Les toits en pointes sont déjà en correction (tâche `monde_toits_pointes`) : compte-les sans les détailler.
2. **Relever chaque écart**, bâtiment par bâtiment, avec son id dans le maître (retrouvé par sa position), sa position WGS84 et sa classe :
   - en trop ;
   - manquant ;
   - hauteur fausse ;
   - toit faux ;
   - teinte ou matériau faux ;
   - modèle mal proportionné ;
   - silhouette marquante oubliée ;
   - sol, quai ou relief faux.

   Pour chaque écart, dis la cause probable : source, outil, fiche ou exclusion. Pour une hauteur ou un toit, contrôle d'abord la mesure sur le LiDAR HD : Google Earth ne fait pas foi.
3. **Bâtiments de bord d'eau qui méritent leur propre modèle** : ceux, vus à moins de 300 m de l'eau navigable, dont la façade type trahit trop la réalité (façade très particulière, silhouette connue des marins, grand bâtiment au premier plan). Liste-les par ordre de priorité, avec pour chacun la raison, la distance à l'eau, la taille et un coût estimé (`# ESTIME`, d'après les modèles déjà faits : MuMa, ENSM, les huit de l'horizon). Ne modélise rien.

Ne corrige rien. Le tableau des écarts va dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_passe_google_earth_<secteur>.csv`. Nos images annotées, jamais celles de Google Earth, vont dans `D:\CLAUDE_CODE\_SIMU\captures\monde_passe_google_earth\<secteur>\`. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_passe_google_earth_<secteur>.md`, 20 lignes au plus : nombre d'écarts par classe et par endroit, causes, liste des modèles proposés avec leur coût total. Réponse finale : six lignes au plus.
