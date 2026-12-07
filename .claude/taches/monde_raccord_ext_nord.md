Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Ponytail ultra : fais le plus petit changement complet. Réemploie l'existant avant d'écrire du code neuf. N'ajoute rien qui n'est pas demandé. Conteste, avant de la faire, toute part de la demande que le besoin ne justifie pas. Ton compte rendu finit par ce qui n'a pas été fait ou vérifié. Applique à la lettre les règles et les décisions d'ETDEL. Note un écart à la réalité comme connu et admis ; ne signale que les contradictions entre règles ou les impossibilités physiques.

Tu contrôles le raccord de la **voie de l'extrême nord** et tu le corriges s'il le faut. Elle compte trois tuiles :
- 9/259/171 : `base_flandre`, XX3FLAND, rang 70 ;
- 9/258/171 : `base_opale`, XX3OPALE, rang 71 ;
- 9/258/172 : `base_opale_sud`, XX3OPSUD, rang 72.

C'est un rôle étendu à Fable par ETDEL le 20/11/2026 (`D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_manche_tuiles.md`). Lis aussi :
- `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` ;
- les règles des voies, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`.

Tes rangs vont de 70 à 79. Ton scratchpad est le sous-dossier `ext_nord\`.

Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\manche_ext_nord`, branche `chantier/manche_ext_nord` (6f5a689).
- L'orchestrateur y a repris `chantier/3D` à 494a3ca : l'extrême sud 9/253/174 et le large 9/257/172, `base_large_berck`, XX3LBERK.
- Il y a copié les MNT, dérivés, aperçus et cellules des fenêtres reprises, et `build\monde` de `chantiers\3D` (ad968053e043).
- Ce monde n'a pas les trois tuiles de la voie.

Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Tu peux lire `chantiers\3D` pour comparer, sans jamais y écrire.

À lire d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` :
- `monde_base_259_171.md`, `monde_base_258_171.md`, `monde_base_258_172.md` (les trois tuiles ; reprends chaque point « pour Fable ») ;
- `monde_base_258_173.md` et `monde_raccord_258_173.md` (la voisine Sud) ;
- `monde_cours_eau_classement.md`, `monde_outils_tuile.md`.

Ensuite `docs/30_monde.md` § 7.4.2, 7.5.2, 7.6.4, 7.12.1 et les questions 56, 57, 59, 60 et 62.

## Règle d'ETDEL (21/11/2026)
La côte et les fonds suivent la recette et les règles :
- trait de côte à la PM du coefficient 95 ;
- fonds du relevé de la carte (§ 7.4.2, § 7.6.4) ;
- mesures seulement là où la carte ne dit rien ;
- à défaut, une cote `# ESTIME` dite.

## 0. Monde de la copie
Premier monde après une reprise. La chaîne dure plus d'une heure : lance-la en arrière-plan.
1. `grilles --controle`, une seconde fois s'il s'arrête sur « fonds_25 change ».
2. `monde --controle` **complet**.
3. `donnees_moteur --monde --controle`, puis `paquet --monde --controle`.
4. Recette et preuve.

Ce monde sert de base au contrôle. Dis sa version.

## À contrôler
Aux bords de la voie et aux tuiles de 11 qui se touchent de part et d'autre :
- Méridien 2,109375° E, entre XX3OPALE et XX3FLAND : Gravelines, l'Aa.
- Parallèle 50,7364551° N, entre XX3OPALE et XX3OPSUD : la rade et l'avant-port de Boulogne.
- Parallèle 50,2893393° N, entre XX3OPSUD et XX3BSOMM : l'Authie.
- Méridien 1,40625° E, entre XX3OPALE / XX3OPSUD et le large (XX3LBERK au Sud ; au Nord, la tuile 9/257/171 n'est pas au monde).
- Les coins.

Sur chacun de ces bords :
- **Relief et fonds**, aux niveaux 11 et 9 et dans `fonds_25` : aucune maille sans source. Trait de côte, isobathes et estrans continus d'une tuile à l'autre.
- **`terrain.glb`** : sans fente ni marche visible. Le contrôle des bords de `monde --controle` passe.
- **Coutures** (`base_couture`) : isobathes jointives sur chaque bord.
- **Coutures à terre** : marche de 0,20 m au Sud de XX3OPSUD et de 0,06 m au Nord, avec des sites des RAM différents. Dans la tolérance de la règle (14,1 cm admis au raccord de 9/254/174), ou défaut ?
- **Coin 1e-7°** : `base_large_sussex` arrondit le parallèle à 50,7364552° N. Si `grilles` s'arrête sur le coin avec `base_large_berck` ou `base_large_sussex`, dis-le.

Points des agents des tuiles, à juger :
- **Boulogne** : la vue `captures\monde_base_258_172\03_boulogne_jointure_XX3OPSUD_XX3OPALE.png` montre des formes à vérifier : la digue Carnot, la rade, l'avant-port, la darse, le port de marée. Relis la carte du SHOM de la collection d'ETDEL (01-LeTreport-Belgique et toute carte de Boulogne). Range les vues dans `captures\monde_raccord_ext_nord\carte_shom\`. Juge le trait de côte, les ouvrages et les fonds. Les témoins de l'avant-port (2,81 m) et de la darse (3,00 m) ne reposent que sur cinq sondes chacun. Corrige à la source si la carte le dit.
- **`accrocher_limite`** (`derives.py`) : la clé rattrape les deux bouts de côte posés 0,1 mm dans la fenêtre. Est-ce la bonne correction, ou le défaut est-il au bout de côte, dans la fiche ou le maître ?
- **Couture du contour de la carte** à 50,69° N (Équihen), dans la fenêtre.
- **La Canche et l'Authie** gardées en mer, sans barrière ; Étaples et la Liane en décor derrière leurs barrières. Le bassin Loubet est à noter pour un `[[plans_eau]]`, comme Dunkerque port Est.
- **Dunkerque** : 1 023 mailles `# ESTIME` aux bassins du port Ouest. Écluses Charles-de-Gaulle, Watier et Trystram pour `[[plans_eau]]`. Relis les sondes de la carte si elle en porte.

## Preuves demandées par la session monde avant la fusion
Elles sont obligatoires :
1. Les MNT de `base_flandre` et `base_opale` redonnent les mêmes octets depuis que le code d'origine « Copernicus GLO-30 » est passé de 10 à 11 dans `base_fonds.py`.
2. Les clés neuves de `base_fonds` et de `derives` sont sans effet sur les autres fenêtres. Ce sont les tranches de la carte sur les rivières (`blanc_tranches`), `derives.plans_plats` et `[derives].accrocher_limite`. Les cellules et dérivés existants restent aux mêmes octets ; montre-le au moins pour XX3BSOMM, XX3LHAVR et une fenêtre du Havre ou de Port 2000.

## À corriger, si c'est un défaut
- Fais la plus petite correction, à la source : fiche d'une des trois fenêtres, outil de la base ou `grilles`. Ne retouche jamais une sortie.
- Certaines corrections ne se font pas ici. C'est le cas si elle changerait les octets d'une fenêtre hors de la voie (`base_baie_somme`, `base_large_berck`, `base_large_sussex`…), ou si elle touche un outil commun d'une façon qui change les autres voies. Décris-la, chiffre-la, et arrête-toi sur ce point.
- Rejoue ensuite la chaîne jusqu'au monde : deux passes aux mêmes octets, recette `--monde` CONFORME, preuve passée, `monde --controle` complet au bout, puis `paquet --monde --controle` à la même version.
- Ne touche ni aux maîtres du Havre, de Port 2000, d'Antifer et de l'estuaire, ni à leurs cellules, ni à `docs/`, ni à `outils/monde_socle/maree_*.py`.

Vues dans `D:\CLAUDE_CODE\_SIMU\captures\monde_raccord_ext_nord\` : trois au plus, dont Boulogne avec les sondes de la carte et une jointure.

N'écris que dans ta copie, le scratchpad (`ext_nord\`) et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus : d'autres sessions font tourner des chaînes Monde sur la machine.

**Commit** sur `chantier/manche_ext_nord`, même sans correction.
- Identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*`.
- Message en français, commençant par « Monde, travail en cours vers 0.29.0 — raccord de la voie de l'extrême nord : ».
- Aucune mention de l'outil de développement, aucune ligne Co-Authored-By.
- En-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord_ext_nord.md`, 20 lignes au plus, avec :
- chaque point : cause, jugement, correction ;
- les deux preuves ;
- monde, recette, preuve ;
- le commit ;
- ce qui n'a pas été fait ou vérifié.

Termine par les références. Réponse finale : cinq lignes.
