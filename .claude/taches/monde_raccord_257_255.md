Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu contrôles le raccord des tuiles 9/257/171 (`base_douvres`, XX3DOVER, et la marge de `base_opale`, XX3OPALE éd. 2) et 9/255/171 (`base_brighton`, XX3BRIGH). C'est le rôle étendu à Fable par ETDEL le 20/11/2026 (`D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_manche_tuiles.md`). Lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` et `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` (Ponytail ultra) : tu es dans la **voie de la côte anglaise est**.

Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_est`, branche `chantier/manche_angl_est` à a175ce3, monde a15f105bb0f0 (disque = manifeste ; recette CONFORME et preuve 27/27 sur 5ac97190dbc3, puis `monde --controle` et `paquet` passés). **Cette remise est acceptée par « monde » telle quelle : ne réécris ni `build\`, ni les MNT, ni la branche.** Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts : sous-dossier `angl_est\raccord2\` de ton scratchpad.

À lire : tâches `monde_base_257_171.md`, `monde_base_255_171.md`, `monde_chaine_257_255.md` et leurs journaux (dans `journal\`), `journal\monde_raccord_256_171.md` (ton modèle) ; `docs/30_monde.md` § 7.3.4, 7.4, 7.5.2, 7.6.4, 7.10.5, 7.12.1, questions 45, 59 et 60.

## Règles d'ETDEL
- 21/11/2026 : trait de côte à la PM95, fonds du relevé de la carte, mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.
- 24/11/2026 : à la lettre, sans cas particulier ; un écart se note.
- 26/11/2026 : § 7.10.5 (chenaux, classe G) ; marge faite avec les sources de la voisine ; couture jugée par `base_couture` tel qu'il est.
Écarts déjà accordés, à ne pas rouvrir : Peacehaven (journal 255, 28/11) ; Kingsdown et les 8 mailles de Calais (XX3OPALE) ; le Ridge plus profond (classe G) ; Littlehampton asséchant ; The Canal à terre.

## À contrôler (lecture seule)
- **Terrains 3D** : `terrain.glb` de 9/257/171, 9/255/171 et de leurs tuiles de 11 face aux voisines (9/256/171, 9/258/171, 9/254/171 s'il existe, 9/254/172, 9/255/172, 9/257/172) : ni fente ni marche ; comparés sommet à sommet aux bords.
- **Côte et ports** : Douvres (Western Docks moins profond que le publié : jugement), Folkestone et Rye en décor, Shoreham et Littlehampton simulés, Brighton Marina en décor ; barrières sur les contours OSM ; classement relu face à ses sources.
- **Relief** : South Foreland, Shakespeare Cliff, Beachy Head n'est pas à toi ; Brighton, Rottingdean : hauteurs face à une source ouverte ou à la Pub 191.
- **Cellules** : XX3DOVER, XX3BRIGH, XX3OPALE éd. 2 lues par GDAL ; isobathes jointives avec XX3HASTI, XX3OPALE, les cellules du large ; mentions complètes.
- **Question 59** : chiffre l'estran du sol de nos deux tuiles par `monde.py` tel qu'il est ; ne touche pas `monde.py`.

## Si c'est un défaut
Décris-le, chiffre-le, donne la plus petite correction à la source (fiche ou outil de base) **sans la faire** : l'orchestrateur la remettra à « monde » à part. Un défaut qui rend la remise fausse au point de la retirer : dis-le en tête du compte rendu.

Vues dans `D:\CLAUDE_CODE\_SIMU\captures\monde_tuiles\9_257_171\raccord\` et `9_255_171\raccord\` : deux au plus par tuile (dont une jointure 3D). N'écris que dans ton scratchpad, les dossiers des vues et le journal. N'arrête que tes propres processus ; rien de plus de 10 min sans script gardé en arrière-plan.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord_257_255.md`, 15 lignes au plus : chaque point (constat, jugement, correction proposée) ; ce qui n'a pas été fait ou vérifié ; références. Réponse finale : cinq lignes.
