<!-- ETDEL © 2026 — tâche monde_complements_254_171 (voie ouest de la côte anglaise, 28/11/2026) -->
**Règles de travail (ETDEL, 24/11/2026)** : le plus petit changement complet ; rien d'ajouté qui n'est pas demandé. Quand une règle ou une décision d'ETDEL couvre le cas, applique-la telle qu'elle est écrite ; l'écart au réel se dit au compte rendu comme écart connu et accepté. Le compte rendu finit par ce qui n'a pas été fait ou vérifié.

Tu tournes sans personne pour te répondre : ne pose aucune question et note tes choix.

Tu es l'agent `monde_socle` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`) de la **voie ouest de la côte anglaise**. Règles : `monde_voies_regles.md`. Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest_171`, branche `chantier/manche_angl_ouest_171` (c0d7b1b, phase 1 de `base_solent` faite). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts : scratchpad, sous-dossier `angl_solent\`.

À lire : le journal `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_254_171.md` (§ 6, Portsmouth et Langstone ; § 8, couture) et l'en-tête de `outils/monde_socle/base_fonds.py` (`[[fonds.chenaux]]`).

**Pas de chaîne du monde** : « monde » fait tourner la sienne. Seulement le MNT de `base_solent`, ses dérivés et ses coutures, qui sont des passes courtes.

## Décisions de l'orchestrateur général (28/11/2026), telles quelles
Règle d'ETDEL : un port fermé à la BM, ou trop court, reçoit la profondeur publiée le long de son chenal et à ses postes. « Si c'est plus profond dans notre simu, ça me va. » Aucune profondeur inventée.

## 1. Kendalls Wharf (Langstone)
- Lis l'avis du Langstone Harbour Board 1/2019, « Depths at Kendall's Wharf ». Le téléchargement est autorisé, sans compte, s'il est rangé dans `Monde\sources\telechargements\<dossier>\` avec sa ligne en fin de `registre.csv` et sa ligne `TABLE`, ajoutées à la main.
- **S'il donne une cote publiée** : pose un `[[fonds.chenaux]]` du quai jusqu'à l'eau reliée à la mer à la BM.
  - Cite la source et son zéro tels qu'ils sont dits.
  - Axe et largeur sont `# ESTIME`, avec leur méthode.
- **Sinon** : Kendalls Wharf passe en décor dans `[eau.classement]`. L'écart est listé pour ETDEL.

## 2. Portsmouth, Continental Ferry Port
- Le bout de la route du ferry n'est qu'à 1,3 m sous le ZH : ce n'est pas acceptable.
- Cherche la profondeur publiée des postes du Continental Ferry Port et de leur accès : Pub 191, Portsmouth International Port, KHM Portsmouth.
- **Si tu la trouves** : pose un `[[fonds.chenaux]]` pour l'accès et un pour les postes, de la même façon qu'au point 1.
- **Sinon** : arrête ce point, n'écris rien et remonte-le avec ce que tu as lu.
- Contrôle : chaque poste est relié au large à la BM, à la profondeur publiée.

## 3. Tronçon de 219 m (mesure, sans correction)
Les zones de sondes de XX3WIGHT et de XX3SOLNT discordent sur 219 m le long de leur bord commun, de 424 à 643 m du bout Ouest : 2–5 m d'un côté, 5–10 m de l'autre. Pourtant le MNT est égal au bit sur la couture.
- Trouve la cause dans `derives.py` : lissage, simplification, ou isobathe tirée dans chaque fenêtre à part.
- Dis si elle se retrouve sur d'autres coutures déjà faites.
- Donne le remède le plus petit, sans l'appliquer, et les dérivés qu'il changerait.

## 4. MNT et contrôles
- MNT de `base_solent` en deux passes aux mêmes octets.
- `derives --zone base_solent` : contrôle du groupe 1 ok.
- `base_couture base_wight base_solent` : mer égale au bit.
- `base_wight` non touché.
- Commit : « Monde, travail en cours vers 0.29.0 — tuile 9/254/171 : Kendalls Wharf et Continental Ferry Port aux fonds publiés ». Identité theptitprince par la commande (`GIT_AUTHOR_*` et `GIT_COMMITTER_*`), aucune mention de l'outil, aucune ligne Co-Authored-By, aucun MNT ni donnée tierce dans git.
- Si le point 2 est arrêté, commite quand même le point 1, et ne dis que lui dans le message.
- Ne touche ni à `base.toml`, ni à `base_hastings.toml`, ni à `docs/`, ni aux outils communs. N'arrête que tes propres processus. Pas de push.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_complements_254_171.md`, 15 lignes au plus :
1. Kendalls Wharf ;
2. Portsmouth ;
3. tronçon de 219 m ;
4. MNT, dérivés, couture ;
5. commit ;
6. ce qui n'a pas été fait ou vérifié.

Références à la fin. Réponse finale : cinq lignes.
