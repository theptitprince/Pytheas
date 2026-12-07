Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (commit 7673266). Lis `docs/30_monde.md` : § 7.5.3 (anneaux), § 7.8.1 (étape 7, bâti), § 7.9.3 (charte) et la question 36. Lis aussi ton étude `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_front_de_mer_etude.md`, dont les scripts sont dans `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\2019d350-6900-4e98-bde0-12f06637eeaa\scratchpad\fdm\`.

## Décision d'ETDEL (18/11/2026) : « Oui, ordre proposé »
L'ordre retenu est le suivant :
1. le bâti vu de l'eau à moins de 300 m, enrichi par script ;
2. six à huit modèles de la ligne d'horizon ;
3. la bande de 300 m à 1 km.

Premier pas : **un prototype à soumettre à ETDEL avant toute production**.

## But : le prototype de l'enrichissement, et le contrat des niveaux de détail
1. **Méthode.** Écris l'enrichissement du bâti collé à la charte, sans photoplacage et sans rien inventer. Chaque règle a sa source ou est marquée `# ESTIME`. Ce qu'il apporte :
   - les toits tirés du LiDAR HD (MNS déjà téléchargé) : pans, terrasses, acrotères ;
   - le rythme des fenêtres et des étages par style (ceux de `[terre.bati]` : reconstruction Perret, hangar, immeuble…) ;
   - le rez-de-chaussée et les débords.

   Fais-le comme une étape de l'outil du bâti du monde, désactivée par défaut et activée par une option ou une clé de fiche. Le monde produit aujourd'hui doit rester identique au bit tant qu'elle n'est pas activée ; vérifie-le.
2. **Échantillon.** Une vingtaine de bâtiments à moins de 300 m de l'eau, de tous les types : immeubles Perret du front de mer, hangars des bassins, entrepôts, un équipement, un réservoir. Choisis-les dans la carte de l'étude.
3. **Planches pour ETDEL.** Pour chaque bâtiment, avant et après, vus de l'eau à hauteur de passerelle (10 et 25 m), à 100 et 300 m. Faites sans fenêtre (Blender ou Godot `--headless`, ce que l'outil des planches emploie déjà). Dépose-les dans `D:\CLAUDE_CODE\_SIMU\captures\monde_bati_enrichi\`.
4. **Coût mesuré** sur l'échantillon, en triangles, octets et temps de lecture dans Godot, puis extrapolé aux 1 031 bâtiments de moins de 300 m.
5. **Contrat des niveaux de détail.** Propose-le précisément, sans le coder : un fichier de bâti par tuile et par niveau, chargé par les anneaux actuels (défaut de la question 36), ou mieux si tu le justifies. Dis ce qui change dans l'index, la recette et Phileas.

**Fichiers** : `outils/monde_3d/` seulement. L'étape reste désactivée, sans rien changer à `build/monde/`. Aucun commit. Un autre agent fait tourner en ce moment les contrôles de `monde.py` sur `build/monde/` : n'y écris rien et ne relance pas le monde. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. N'ouvre aucune fenêtre sur l'écran d'ETDEL. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_bati_enrichi_prototype.md`, 25 lignes au plus : méthode et sources, échantillon, planches, coûts, contrat proposé, douteux, références. Réponse finale : six lignes au plus.
