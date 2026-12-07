Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (commit 7673266). Lis `docs/30_monde.md` : § 7.5.2, dont le point neuf « Port d'une ville », et § 7.8.1, étape 7 (bâti). Lis aussi l'étude `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_front_de_mer_etude.md` (visibilité depuis l'eau ; scripts dans `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\2019d350-6900-4e98-bde0-12f06637eeaa\scratchpad\fdm\`).

## Décision d'ETDEL (18/11/2026)
Constat à l'essai : « sur LH, il manque tout Sainte-Adresse ». Sa règle : « quand on fait le port d'une ville, il faudrait faire tout l'urbanisme (en plus des amers remarquables) collé au port, urbanisme visible du navire ».

## But : l'urbanisme visible du navire au maître du Havre
1. **Emprise.** Définis par script, sans tracé à la main, l'emprise de l'urbanisme collé au port du Havre et visible de l'eau navigable :
   - bâti de la BD TOPO dont une façade se voit de l'eau (fond à plus de 2 m sous le ZH) ;
   - œil à 25 m au-dessus de l'eau, passerelle d'un ferry, `# ESTIME` ; jusqu'à 3 km ;
   - relief et bâti comme masques, comme dans l'étude.

   Elle comprend Sainte-Adresse et la ville vue de l'eau hors du rectangle actuel. Elle s'arrête là où la ville cesse d'être continue avec le port. Dis le critère et ses chiffres. Inscris-la à la fiche du Havre comme une clé du bâti lue par l'outil, avec sa méthode en commentaire. Elle ne change pas le contour d'eau du maître.
2. **Bâti.** L'étape 7 fait entrer au maître le bâti de la BD TOPO de cette emprise, au-delà du rectangle et du contour, avec les mêmes règles qu'aujourd'hui : hauteurs, styles, exclusions de la fiche, faîtage sous le terrain. Le MNT sous ce bâti est celui que le monde y pose, celui de la base ; dis lequel l'outil lit pour le faîtage. Ajoute aussi les amers remarquables de cette emprise déjà au maître ou à la liste d'ETDEL. Sainte-Adresse compte par exemple Notre-Dame-des-Flots et le Pain de Sucre : vérifie ce qui y est déjà, et n'en invente aucun.
3. **Chaîne.** Lance la chaîne du Havre jusqu'aux cellules, toujours en édition 4. Les cellules ne doivent pas changer, le bâti hors de la zone à données n'étant pas exporté ; dis-le, avec leurs md5 avant et après. Inscris les écarts au gel s'il le faut. Fais une comparaison table par table du maître (`C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\2019d350-6900-4e98-bde0-12f06637eeaa\scratchpad\cmp.py`) : seul BUISGL et ses ids doivent changer, plus les amers s'il y en a.
4. Dis ce que la production du monde (`outils/monde_3d/`, à ne pas lancer) devra faire pour construire ce bâti hors du contour : lit-elle le bâti du maître hors du contour, et sur quel terrain ? Et ce que la recette devra admettre.

**Fichiers** : `outils/monde_s57/` (bâti), la fiche `config/zones/le_havre.toml` (section du bâti), `maitres/le_havre/`, et sous `build/` les sorties du Havre seulement. Sauvegarde le maître avant d'écrire. Ne lance ni `grilles`, ni `monde`, ni `paquet`, ni la recette. Aucun commit, aucun téléchargement. Si la BD TOPO déjà sur le disque ne couvre pas Sainte-Adresse, dis-le et arrête-toi là.

D'autres agents travaillent en même temps : l'un dans `outils/monde_3d/` (prototype du bâti enrichi), l'autre sur `build/monde/` (contrôles). N'y écris rien. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_urbanisme_visible_le_havre.md`, 20 lignes au plus : critère et emprise, bâtiments et amers entrés, contrôles, cellules, ce que le monde devra faire, douteux, références. Ajoute une carte de l'emprise dans `D:\CLAUDE_CODE\_SIMU\captures\monde_urbanisme_visible\`. Réponse finale : six lignes au plus.
