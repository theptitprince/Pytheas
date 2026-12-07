Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_recette` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_recette.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`. Lis le compte rendu `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_recette_decor_lointain.md`.

## Le trou de la recette
À l'essai, ETDEL a vu le MuMa « fusionné avec l'ancien bâtiment ». Le modèle `muma_le_havre`, posé par l'objet LHV-BUISGL-8591 du maître du Havre, recouvre quatre bâtiments du maître de port_2000 (PDM-BUISGL-0163, -0169, -2146, -2147), construits dans le bâti collé. La recette est pourtant CONFORME (38 sur 38). Le contrôle « Bâti collé ↔ maître » compte bien des bâtiments « portés par le modèle d'un remarquable », mais seulement à l'intérieur d'un même maître, semble-t-il.

## But
Le plus petit changement de la recette pour qu'elle le détecte, quel que soit le maître : aucun bâtiment construit dans le bâti collé dont l'emprise est sous un modèle posé (remarquable, amer, ajout de fiche, décor lointain). Pour l'emprise du modèle, prends sa boîte au sol tournée de son cap, ou son empreinte si le catalogue la donne. Fixe un seuil de recouvrement et dis lequel, avec sa raison. Ajoute le défaut correspondant à la preuve : un bâtiment remis sous un modèle d'un autre maître.

**Contrôles** : sur le monde déjà produit (`build/monde/`, sans le régénérer), `recette --monde` doit relever ce cas sur les quatre bâtiments, et dis s'il y en a d'autres. `preuve --monde` doit détecter tous ses défauts. Un agent `monde_s57` corrige en ce moment le maître de port_2000 : ne relance pas le monde, et n'écris que dans `outils/monde_recette/`. Aucun commit. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_recette_bati_sous_modele.md`, 10 lignes au plus. Réponse finale : quatre lignes.
