Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D`, à partir de 48a0b03 (monde 5fd0733d1a04 dans `build/`, recette 0/136, preuve 27/27). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

À lire d'abord : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_manche_tuiles.md`, puis dans `journal\` : `monde_base_255_175.md` et `monde_raccord_255_175.md` (point « Classement proposé »). Ensuite `docs/30_monde.md` § 7.5.2 (cours d'eau, « on décide par bassin », barrière invisible), § 7.6.6 et § 7.4.2.

## 1. Classement des cours d'eau en eau de la base
La Seine, la Risle, la Touques (avec l'avant-port de Deauville), l'Orne (avec l'avant-port de Ouistreham), la Dives, le canal de Caen à la mer. La Seulles reste à terre (entrée sous 35 m) : note seulement l'endroit de sa future barrière.
- Règle (§ 7.5.2) : simulé si la partie est naviguée en commerce par des navires de 50 m (un poste à quai de commerce accessible) ; sinon décor, derrière une barrière invisible.
- Pars du classement proposé au raccord (carte et OSM seulement) et **confirme-le** par les instructions nautiques du SHOM (accès libre, sans compte) et les sites des ports (Ports de Normandie, HAROPA, Caen-Ouistreham). Cite chaque source.
- La Seine : sa partie naviguée en commerce est simulée ; dis jusqu'où dans la base (bord Est de la tuile 9/256/174).
- Écris le classement dans les fiches (`[eau]` de `base.toml`, `base_caen.toml`, `base_seine_aval.toml` selon le lieu) : pour chaque cours d'eau, simulé ou décor, la source, l'endroit de la barrière (coordonnées WGS84).
- **Barrière** : trace-la au maître, comme le dit le § 7.5.2 (défaut : face de contact sans maillage, montrée au seul poste instructeur). Si la chaîne de la base n'a encore aucun moyen de la porter, ne crée pas d'outil : dis-le et écris seulement le tracé dans la fiche.
- Un cours d'eau en décor n'a pas besoin de fonds détaillés : ne touche pas à ses fonds actuels. Si la Dives et la Touques sont confirmées en décor, dis que la question 51 tombe.

## 2. Avant-port de Ouistreham en estran dans XX3SEINE
79 mailles (4,9 ha) y sont en estran dans la cellule, alors que le MNT le porte dragué à 3,2 m. Cause relevée : le recul des dérivés (`outils/monde_s57/derives.py`) sur deux mailles de 25 m, que la base ne compense pas. Pour cette tâche, `derives.py` t'est confié (exception au périmètre de `monde_s57`). Corrige à la source, au plus petit, sans changer les cellules des maîtres (Le Havre, Port 2000, Antifer, estuaire : mêmes octets). Chiffre ce qui change dans XX3SEINE et XX3PCAEN ; édition suivante si leurs octets changent.

## 3. Sondes du canal de Caen
Le journal `monde_base_255_175.md` dit les sondes du canal prises sous le ZH de la mer. Vérifie qu'elles sont au zéro du port de Ouistreham (§ 7.5.2, plan d'eau tenu par une écluse). Si elles ne le sont pas, corrige-les ; dis la source du zéro.

## 4. Chaîne et contrôles
Ce qui change seulement, puis : coutures de base, `grilles --controle`, `monde --tuile` sur les tuiles touchées (et leurs voisines `--controle`), `donnees_moteur --monde`, `recette --monde`, `paquet --monde`, preuve. Deux passes aux mêmes octets, recette CONFORME, preuve passée, `monde --controle` au bout.

Vues dans `D:\CLAUDE_CODE\_SIMU\captures\monde_cours_eau\` : une planche des barrières sur la carte, l'avant-port de Ouistreham avant et après dans la cellule. Trois vues au plus.

Ne touche pas à `docs/`. N'écris que dans ta copie, le scratchpad, `Monde\sources\telechargements\` et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus.

**Commit** sur `chantier/3D`, une fois les contrôles passés :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ;
- en-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_cours_eau_classement.md`, 20 lignes au plus : le classement, cours d'eau par cours d'eau, avec ses sources et sa barrière ; ce que porte (ou non) la chaîne pour la barrière ; l'avant-port de Ouistreham ; les sondes du canal ; monde, recette, preuve ; les commits. Termine par les références. Réponse finale : cinq lignes.
