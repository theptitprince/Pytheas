<!-- ETDEL © 2026 — tâche octets_classes (agent monde_recette) -->
# Outil des octets : classes manquantes

Lis d'abord le cadre : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_cadre_30_11.md`. Ta copie : `chantiers\octets_classes`, branche `chantier/octets_classes`.

## Constat
`outils/monde_recette/octets.py` s'est arrêté sur des écarts « hors classe » qui sont attendus. Journaux des chaînes :
`C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\587598b7-da53-4337-8831-51227bc84e4a\scratchpad\chaine_9896.log`, `chaine_C.log` et `chaine_D.log` (fin de fichier, « ARRET : … hors classe »).

## À faire
1. Ajoute les classes suivantes, chacune listée et justifiée :
   - **aperçus** : `build/apercus/<zone>/…` d'une zone nommée par `--zones` ;
   - **copie de travail** : `build/enc/ENC_ROOT/…`, admise seulement si la même cellule sous `build/monde/ecdis/ENC_ROOT/` est égale ou admise ;
   - **dérivés à contenu égal** : `build/derives/<zone>/*.gpkg` d'une zone non nommée, admis si toutes ses couches sont égales par lecture (cas du build antérieur à la date fixe) ;
   - **rapports** des zones nommées ;
   - **plans_eau.json** quand `maree/plans_eau.json` a changé dans le dépôt entre `--toml-avant` et HEAD ;
   - **bâti** (`remarquables/bati_*.glb`) des tuiles où un maître nommé a changé ;
   - **classe I** : seulement s'il existe un fichier de sortie mesurable ; sinon, dis pourquoi elle n'a pas sa place dans cet outil.
2. Essai dans `test_octets.py`, une ligne par classe, et un écart hors classe qui reste un arrêt.
3. Preuve : rejoue l'outil sur les trois relevés de ces journaux (les `.sha` du scratchpad : `octets_apres_q59.sha`, `octets_apres_A.sha`, `octets_C.sha`, `octets_D.sha`, s'il existe). Les arrêts de C et de D doivent tomber, et il ne doit rester que les vrais hors classe, listés.
