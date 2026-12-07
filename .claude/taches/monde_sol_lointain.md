Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D`). Lis dans `docs/30_monde.md` les § 7.8.1 (étape 10, habillage) et 7.9.5, puis les comptes rendus `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_sol_lointain.md` (le constat) et `monde_pyramide_sol_decor.md` (le sol dessiné d'aujourd'hui, `HORS` dans `monde.py`, `sol.py`).

## Le constat d'ETDEL (18/11/2026) : « sans couleur de sol, c'est dur à estimer pour le lointain »
Hors des maîtres habillés, la terre est un seul gris, celui du port du Havre (`HORS`, `# ESTIME`) : 75 % des pixels au niveau 11, 68 % au 13. La vue n'est pas en cause.

## But : la terre hors des maîtres dessinée par classes d'occupation du sol
Le plus petit changement : la même méthode que le sol des maîtres (`sol.py` : classes tracées d'OpenStreetMap, couleurs mesurées sur la BD ORTHO, jamais photoplaquée), appliquée hors des contours sur toute l'emprise du monde, à la résolution de l'image de chaque niveau. Classes OSM `landuse` / `natural` présentes dans l'extrait Geofabrik déjà employé (`telechargements/osm_geofabrik/haute-normandie-261102.osm.pbf` et `basse-normandie-…`) : au moins bois et forêt, prairie, culture, zone bâtie, industrielle, lande, zone humide, falaise, plage ; leurs couleurs mesurées sur la BD ORTHO (`telechargements/ign_decor_baie_de_seine`, médiane par classe, hors du port), chacune avec sa source dans l'outil. Sans classe OSM : le gris d'aujourd'hui, ou une couleur de campagne mesurée, à toi de dire laquelle et pourquoi. Estran et estran bas inchangés (altitude). Sentinel-2 interdit (licence non commerciale) ; aucun téléchargement.

**Fichiers** : `outils/monde_3d/sol.py` et `monde.py` (image du sol) seulement. Aucun commit. Un autre agent vient de travailler sur `banque/` et `config/zones/le_havre.toml` : n'y touche pas.

## Contrôles
`python -m outils.monde_3d.monde --tuile 11/1024/699 --tuile 13/4098/2798 --tuile 15/16393/11186 --controle` : contrôles d'aujourd'hui passants (le sol dans les maîtres égal à l'ancien hors des bords de classe) ; part de chaque classe par niveau ; une capture de l'image de deux tuiles (11 et 13) dans `D:\CLAUDE_CODE\_SIMU\captures\monde_sol_lointain\`. Mesure aussi la couverture OSM en classes sur le Pays de Caux et le Calvados (part de terre sans classe). Ne lance pas le monde entier. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_sol_lointain.md`, 25 lignes au plus : classes et couleurs avec leurs sources, lignes changées, contrôles, parts par niveau, couverture OSM, douteux, références. Réponse finale : six lignes au plus.
