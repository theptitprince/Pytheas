Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie nord**. Lis d'abord les règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`. Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_nord`, branche `chantier/manche_nord`.

À lire ensuite, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\` : `monde_manche_tuiles.md`, puis dans `journal\` : `monde_manche_inventaire.md`, `monde_base_255_175.md`, `monde_raccord_255_175.md`, `monde_cours_eau_classement.md`, `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.5.2 et § 7.12.

## 0. Point de départ
Avant toute chose, rejoue dans ta copie `monde --controle`, `recette --monde` et la preuve, et vérifie que le monde de ta copie a le même hachage que celui de `chantiers\3D` au moment de la coupe (il t'est donné au lancement). S'il diffère, arrête-toi et dis-le.

## 1. Tuile 9/256/173, en base seule
Au nord de 9/256/174, de 0° à 0°42' E environ : la côte du pays de Caux au nord de Fécamp et le large. La base, c'est les niveaux 9 et 11 : le niveau 11 le long des côtes, le 9 au large et dans les terres, sans villages ni bâti générique (§ 7.5.2). Pas de zone fine.

- **Sources** : vérifie d'abord ce que le disque couvre (registre, inventaire, téléchargements du 20/11/2026, 5a430f2). Liste ce qui manque et prends-le dans le cadre de l'accord général.
- **Fenêtres** : dis lesquelles couvrent déjà la tuile (`base_fecamp`, `base_dieppe`…) et ce qui manque. Fais celles qui manquent sur le modèle de `base_auge` et `base_caen` : pavage C2, transformateur exact, `[mentions]`, rang de ta voie dans `[maitres]`. Pars des fiches pilotes de `config/zones/` quand il y en a une.
- **Cellules** : une fenêtre avec de l'eau a sa cellule en édition 1 ; une fenêtre toute à terre n'en a pas.
- **Eau** : classe les cours d'eau de la tuile (règle des voies) et donne leurs fonds par la recette.
- **Monde** : fenêtres et tuiles de 11 de la côte dans `config/monde.toml` (lignes de ta voie seulement). Puis `grilles`, `monde --tuile 9/256/173 --controle`, `donnees_moteur --monde`, `recette --monde`, `paquet --monde`, preuve. Deux passes aux mêmes octets, recette CONFORME, preuve passée, `monde --controle` au bout. Les cellules des maîtres et des fenêtres existantes gardent leurs octets, sauf raison dite.
- **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_256_173\` : la tuile vue de haut, la cellule neuve relue, une vue des fonds. Trois vues au plus.

N'écris que dans ta copie, le scratchpad, `Monde\sources\telechargements\` et le dossier des vues.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_256_173.md`, 20 lignes au plus : point de départ ; sources prises ; fenêtres, rangs et cellules ; cours d'eau et fonds ; changements d'outils communs ; monde, recette, preuve ; ce que Fable devra regarder au raccord ; les commits. Termine par les références. Réponse finale : cinq lignes.
