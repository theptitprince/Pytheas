Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Ponytail ultra : fais le plus petit changement complet. Réemploie l'existant avant d'écrire du code neuf. N'ajoute rien qui n'est pas demandé. Conteste, avant de la faire, toute part de la demande que le besoin ne justifie pas. Ton compte rendu finit par ce qui n'a pas été fait ou vérifié. Applique à la lettre les règles et les décisions d'ETDEL. Note un écart à la réalité comme connu et admis.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie de l'extrême nord**. Lis les règles des voies, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`. Lis aussi, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` :
- `monde_raccord_ext_nord.md`, qui décrit les deux défauts ;
- `monde_base_258_171.md` (Calais) et `monde_base_259_171.md` (Dunkerque).

## Règle d'ETDEL (21/11/2026), appliquée à la lettre
La côte et les fonds suivent la recette et les règles :
- trait de côte à la PM du coefficient 95 ;
- fonds du relevé de la carte (§ 7.4.2, § 7.6.4) ;
- mesures seulement là où la carte ne dit rien ;
- à défaut, une cote `# ESTIME` dite.

« La base ignore les ports au détail » (§ 7.5.2) vise les ouvrages et les objets, pas les fonds. Les fonds d'un bassin simulé suivent donc la carte, comme à Calais. Il n'y a pas de contradiction entre les deux règles.

## 1. Calais, Grand Bassin (côté non sûr)
229 mailles (14,3 ha) sont à 8,0 m sous la mention, alors que la carte porte 2,7 à 4,1 m (7 sondes) au sud de la ligne des bouées. S'y ajoute le poste NGV, à 8,9 m pour 4,6 m sur la carte.

Remède retenu : les sondes de la carte priment dans l'aire de la mention, comme le fait `[fonds].sondes_dans_dragues` des maîtres (§ 7.6.4).
- Réemploie ce mécanisme ou son code. Ne l'active que par une clé de la fiche `base_opale`, sans effet sur les autres fenêtres.
- Si les sondes de la fiche ne suffisent pas à tenir la bande de 2 à 5 m, relève sur la carte du SHOM (collection d'ETDEL) les sondes qui manquent.

## 2. Dunkerque, port Ouest (côté sûr)
Deux zones ont des fonds plus faibles que la carte :
- la darse du terminal méthanier : 1 à 8 m au MNT de façade, « 15,0 m » sur la carte, environ 40 ha ;
- le fond Sud du bassin de l'Atlantique : 0 à 13 m pour 17,2 m, environ 18 ha.

Applique le même mécanisme qu'au Grand Bassin de Calais (`rivieres` et `[eau.carte]`, mention et sondes de la carte) :
- les contours de ces surfaces sont relevés sur la carte, dans la fiche `base_flandre` ;
- leur cote est la mention de la carte, avec les sondes qui priment s'il y en a.

Pas d'outil neuf de contours de dragage. Relis au passage le port Est et dis s'il a le même défaut ; ne le corrige que s'il tient dans le même mécanisme.

## Ensuite
- Seules XX3OPALE et XX3FLAND changent. Elles restent en **édition 1**, puisqu'elles ne sont encore ni fusionnées ni livrées.
- Montre que les autres cellules et les MNT des autres fenêtres restent aux mêmes octets (`base_opale_sud`, `base_baie_somme`, `base_large_havre`, et au moins une fenêtre ancienne).
- Dis combien de mailles restent comblées `# ESTIME` à Calais et à Dunkerque.
- Chaîne :
  - `grilles --controle`, relancé s'il s'arrête sur « fonds_25 change » ;
  - `monde --tuile 9/258/171 --tuile 9/259/171` et leurs tuiles de 11, `--controle` ;
  - `donnees_moteur --monde --controle`, puis `paquet --monde --controle` ;
  - `recette --monde`, puis `preuve --monde` ;
  - `monde --controle` complet ;
  - `paquet --monde --controle` une seconde fois, qui doit garder la même version.

  Attendu : deux passes aux mêmes octets, recette CONFORME, preuve passée. Ce qui dure plus de 10 min passe en arrière-plan, par un script à garde `if __name__ == "__main__":`.
- Vues dans `D:\CLAUDE_CODE\_SIMU\captures\monde_fonds_calais_dunkerque\`, deux au plus : Calais et Dunkerque, avec les sondes de la carte sur le MNT.

Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\manche_ext_nord`, branche `chantier/manche_ext_nord` (9507553), monde 22b74f59a9ca. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scratchpad : `C:\Users\Etienne\AppData\Local\Temp\claude\774262282d8ed1b3\2dd73feb-da64-470f-bd02-cd13e8412e45\scratchpad\ext_nord\`. N'écris que dans ta copie, ton scratchpad et le dossier des vues. N'arrête que tes propres processus : d'autres sessions font tourner des chaînes Monde. Ne touche ni à `docs/`, ni à `outils/monde_socle/maree_*.py`.

**Commit** sur `chantier/manche_ext_nord` :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — fonds de Calais et de Dunkerque à la carte : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ;
- en-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_fonds_calais_dunkerque.md`, 14 lignes au plus :
- Calais ;
- Dunkerque, port Ouest et port Est ;
- outils communs, fichier par fichier ;
- octets inchangés ;
- mailles `# ESTIME` ;
- monde, recette, preuve ;
- le commit ;
- ce qui n'a pas été fait ou vérifié.

Termine par les références. Réponse finale : cinq lignes.
