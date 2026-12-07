Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL. Une partie de la tâche relève de `monde_s57` : lis aussi `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`.

## Contexte
ETDEL a rouvert le gel 4 de la Seine aval : « Fait corriger les defauts avant le gel ». Cette tâche **ne corrige rien** : elle chiffre. Pour chaque défaut, il faut :
- la plus petite correction juste ;
- qui la fait : la fiche de zone (`config/zones/seine_aval.toml`, par l'orchestrateur Seine aval) ou un outil commun (session « monde ») ;
- sa durée ;
- si elle tient avant demain 29/11 à 13 h 30, chaîne et 3D rejouées comprises.

## À lire
- Les journaux, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` :
  - `monde_seine_aval_gel4.md`, avec ses « Suite » ;
  - `monde_seine_aval_pylone.md` ;
  - `monde_seine_aval_pieux_pylone.md` ;
  - `monde_seine_aval_navigation.md`.
- La proposition : `D:\CLAUDE_CODE\_SIMU\captures\seine_aval\gel4\gel4_proposition.md`, et les 7 vues du même dossier. Regarde-les.
- Dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` : § 7.6.3, 7.8.1 (étapes 6 à 8), 7.8.4, 7.9.2, 7.9.3, et les questions ouvertes 73 et 74.

## Où
Copie `D:\CLAUDE_CODE\_SIMU\chantiers\seine_aval` : dépôt Monde, branche `chantier/seine_aval`, tête ef7d79a.
- **Lecture seule** : aucune écriture dans la copie, ni dans aucun dépôt.
- Aucune chaîne ; aucun lancement d'outil qui écrit.
- Un script de mesure en lecture est permis dans `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\3590a5fc-0a7e-41f8-9486-6407aea9008f\scratchpad\seine_aval_chiffrage\`.

## Partage avec la session « monde »
« monde » chiffre lui-même ce soir, par ses agents :
- a, BUISGL-3239 ;
- d, le feu d'obstacle ;
- les modèles des points b et c, pylône en treillis et coffre flottant.
**Ne les chiffre pas.** Tu chiffres seulement :
- **e**, les signaux de marée ;
- **f**, les autres défauts des vues, dont Quillebeuf ;
- pour b et c, la part propre à la zone : par quelle clé de la fiche l'amer et le coffre recevraient un modèle, et si le maître a une classe pour un flottant.
Le texte des points a à d ci-dessous reste comme contexte.

## Les défauts
a. **RPJ-BUISGL-3239 posé au lit de la Seine.**
   - Le pied est pris au minimum du sol 3D le long de tout le pourtour (`outils/monde_s57/bati.py:354-370`, `bas = min(plus_bas, egout) − garde`). « monde » a mesuré que prendre `plus_bas` sur la seule partie à terre change 15 autres bâtiments (LHV, PDM, RPJ).
   - Existe-t-il une correction **par la fiche** qui ne touche que 3239 : une clé `[terre.bati]` existante (`hauteurs`, `exclus`, emprise retouchée…) ? Lis le code pour le dire.
   - Sinon, quelle est la plus petite correction de l'outil ?
b. **Le coffre d'amarrage RPJ-MORFAC-0029 rendu en pieu de 3 m, en plein chenal.**
   - La banque (`banque/`, `banque/catalogue.json`) a-t-elle un modèle de coffre ou de bouée d'amarrage employable ?
   - Le gabarit du maître a-t-il une classe pour un flottant (MORFAC CATMOR 7 rendu comme une bouée, ou BOYxxx) ?
   - Où la 3D décide-t-elle du rendu en pieu (`generer.tetes_ducs` ou autre : fichier et ligne) ?
   - Quelle est la plus petite correction : flottant à la flottaison, sans pieu ?
c. **Le pylône rendu en fût blanc plein.**
   - La banque a-t-elle un modèle de pylône en treillis rouge et blanc ? Sinon, que demande-t-il à monde_3d pour le faire : outil de modèle, temps, sources (orthophoto, 24 m de côté à la base, 130 m) ?
   - Comment l'amer reçoit-il un modèle : clé de la fiche ?
d. **Le feu d'obstacle aérien du pylône non posé.**
   - `exporteur.py`, `manquants`, lignes 242–244 : COLOUR et LITCHR exigés, alors que la docstring exempte CATLIT 6.
   - `terre.py` : environ 10 lignes pour écrire le feu dans `LIGHTS_P` sans faire de l'amer un « porteur ».
   - Vérifie ces chiffres. Dis aussi quelles autres zones ont un feu CATLIT 6 que le changement ferait entrer (risque de non-régression).
   - Le SHOM ne donne ni couleur ni caractère : le feu entrerait sans eux, rien n'est inventé.
e. **Les trois signaux de marée non posés** (SISTAW du SHOM : deux échelles, un marégraphe).
   - Ce qu'il faut : table au gabarit, lignes de `terre.py` avec `id_support`, exporteur, 3D.
   - Combien de lignes, quels outils, quel risque pour les autres zones (maîtres sans la table : `controler_maitre` les refuse-t-il ?).
f. **Tout autre défaut visible sur les sept vues.**
   - Quillebeuf rendu en immeubles génériques : est-ce la règle du bâti (styles des murs et toits par les fichiers fonciers, § 7.8.1) appliquée correctement, ou un défaut ?
   - Regarde aussi le silo de Radicatel, les cuves, la vigie.

## Compte rendu, 40 lignes au plus
Une table : défaut, correction la plus petite, qui (fiche ou outil commun, et lequel), lignes ou travail, durée, tient avant 13 h 30 (oui ou non, et pourquoi). Puis ce qui n'est pas vérifié.

**Échéance : 23 h 10 ce soir.** Le PC s'éteint à 23 h 30. Si tu n'as pas fini, rends ce que tu as, le plus utile d'abord : e, puis f.

Écris-le dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_seine_aval_chiffrage_defauts.md` (en-tête ETDEL en commentaire HTML), terminé par ses références, et rends-le comme réponse.
