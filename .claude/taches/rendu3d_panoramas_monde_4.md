Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `rendu3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\rendu3d.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Serveur : `D:\CLAUDE_CODE\_SIMU\chantiers\pyramide`. Cabine : `D:\CLAUDE_CODE\_SIMU\chantiers\pyramide_phileas` (a2163cb). Le monde `manche` est dans `chantiers\pyramide\monde\manche`, version 203432b4defc. Lis d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\`, `rendu3d_panoramas_urbanisme_3.md` et `monde_toits_bas.md`, puis la tâche d'origine `D:\CLAUDE_CODE\_SIMU\.claude\taches\rendu3d_panoramas_urbanisme.md`. Ses règles valent ici : processus, ports, fenêtre, `PYTHEAS_MODELES_TIERS`, E-Flexer, commits.

## But
ETDEL ne peut pas lancer la simulation pour l'instant. Il demande « plein de captures en attendant » pour visiter et vérifier le monde. Fais une **4e série, large**, dans la vraie cabine, vue passerelle, à hauteur d'œil. Reprends les scripts de la série 3 (scratchpad `pano\`).

1. **Les 13 points de la série 3**, mêmes caps et cadrages, pour l'avant/après sur 203432b4defc. La série 3 a relevé des défauts ; dis ce qui en reste :
   - les garages de Sainte-Adresse, faîtage ramené au voisin ;
   - les toits pyramidaux sur base basse, en 05 et 08, à présent plats ;
   - la plaque de la pyramide, en 13.
2. **Un tour du port, de nouveaux points**, chacun avec un panorama de 180° au moins, plus une vue choisie :
   - écluse François Ier et ses ponts ;
   - bassin Théophile-Ducrocq ou bassin de l'Eure, au point navigable le plus proche ;
   - terminal de croisières, à quai ou devant ;
   - entrée de Port 2000 et sa digue ;
   - quai de Port 2000 avec ses portiques ;
   - Grand Canal du Havre à l'entrée, si un navire y tient ;
   - bouée d'atterrissage LHA, en 360° ;
   - mi-chenal entre LHA et les musoirs ;
   - embouchure de la Seine vers Honfleur et le pont de Normandie : décor lointain et base, l'estuaire n'étant pas encore au monde.
3. **Lumière** : quatre ou cinq des points ci-dessus au crépuscule et de nuit, feux et balisage allumés (passe, chenal, Port 2000, Hève). Prends-les seulement si le serveur règle l'heure par le scénario, sinon dis-le.
4. **Vues rapprochées**, à moins de 300 m :
   - deux de bâtiments ;
   - une des cuves de la CIM ;
   - une d'un amer de la Hève ;
   - une d'un musoir.

## Rendu
Les images vont dans `D:\CLAUDE_CODE\_SIMU\captures\monde_panoramas_4\`, numérotées et nommées par endroit.

Fais trois planches :
- `00_planche_tour.png`, le tour ;
- `00_planche_nuit.png`, la nuit, s'il y en a ;
- `00_avant_apres.png`, la série 3 face à la série 4 sur les points touchés.

Regarde chaque image toi-même et note ce qui choque : trou, bâtiment flottant ou enterré, doublon, modèle mal posé, feu absent ou mal placé, couleur fausse. Ne corrige rien ; décris et localise, en Lambert ou WGS84.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\rendu3d_panoramas_monde_4.md`, 20 lignes au plus : points (WGS84, cap), images, ce qui reste de la série 3, ce qui choque, processus vérifiés arrêtés. Réponse finale : cinq lignes au plus, en nommant les six images les plus parlantes.
