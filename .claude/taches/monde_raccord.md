Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`, puis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, dans `D:\CLAUDE_CODE\_SIMU\docs\90_organisation.md` les § 14.3 et 14.5, et **en entier** l'inventaire `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord_inventaire.md` (contrôlé par l'orchestrateur : fusions à blanc rejouées, mêmes arbres). Tu travailles pour l'orchestrateur du monde dans la copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (dépôt Monde, branche `chantier/3D`, HEAD = adfc4a3).

## But : raccorder `chantier/base`, `chantier/antifer` et `chantier/seine` dans `chantier/3D`
Trois fusions, dans cet ordre, chacune par `git merge --no-ff` dans `chantiers\3D` :
1. `chantier/base` (7e75986) : aucun conflit attendu.
2. `chantier/antifer` (3541f3d, travail de l'étape 6 commité le 17/11/2026) : conflits attendus dans `outils/monde_socle/telecharger.py` (insertions au même endroit : garder les deux côtés) et `outils/monde_s57/navigation.py` (sept blocs : prendre le fichier d'Antifer en entier, `git checkout --theirs` ; il contient tout celui de `chantier/3D` plus 48 lignes ajoutées et 16 retirées, vérifié par l'orchestrateur).
3. `chantier/seine` (cb47aff, travail de l'étape 4 commité le 17/11/2026) : conflits attendus dans `telecharger.py` (garder les deux côtés) et `outils/monde_s57/squelette.py` (deux blocs : dans la docstring, garder les deux paragraphes ; dans `ajouter`, garder la condition d'Antifer `if "terre" in o:` et la ligne de Seine `| ({"WATLEV": o["watlev"]} if "watlev" in o else {}))`). `sources/registre.csv` doit se fusionner seul.

Tout conflit qui n'est pas dans cette liste : **arrête-toi** (`git merge --abort`), ne résous rien, et dis-le dans ton compte rendu.

## Avant de commencer
- `git status` de `chantiers\3D` : seul `banque/bati/palette.json` est marqué modifié, par ses seules fins de ligne (`git diff` vide, vérifié) : remets-le (`git checkout -- banque/bati/palette.json`) ; tout autre fichier modifié ou non suivi (hors `build/`, ignoré) : arrête-toi.
- Ne touche ni aux autres copies de travail (`chantiers\base`, `antifer`, `seine`, `amers_3d`, `Monde`), ni aux branches autres que `chantier/3D`, ni aux repères (`git tag` : aucun créé, déplacé ni supprimé), ni à `build/`, ni à `Monde\sources`. Aucun `git push`, aucun `git stash`, aucun `git rebase`, aucun `git reset --hard`.

## Commits
Identité par variables d'environnement, à chaque commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, `GIT_COMMITTER_NAME` et `GIT_COMMITTER_EMAIL` de même. Message de chaque fusion : « Monde, travail en cours vers 0.28.0 — raccord de chantier/<branche> dans chantier/3D : <ce qu'elle apporte, en une phrase ; conflits résolus et comment> ». Aucune mention de l'outil de développement ni de co-auteur (un crochet le refuse).

## Contrôles courts, à toi, après chaque fusion
- Aucun marqueur de conflit laissé : `git grep -nE "^(<<<<<<<|=======|>>>>>>>)( |$)" -- outils maree config sources` vide.
- `python -I -m compileall -q outils maree` passe (Python de `Monde\.venv`).
- Chaque module de `outils/monde_s57`, `outils/monde_socle`, `outils/monde_3d` et `outils/monde_recette` s'importe (`python -c "import outils.monde_s57.exporteur"`… depuis `chantiers\3D`, comme les outils se lancent) ; un import qui échoue déjà sur adfc4a3 est dit tel, sans être corrigé.
- Après la troisième : `sources/registre.csv` sans clé en double, 63 lignes attendues (dis le nombre trouvé) ; `telecharger.py` porte `PORT_2000`, `COINS_BASE`/`BASE`, `ANTIFER` et `SEINE_ESTUAIRE`, et son assertion sur `COINS_BASE` tient à l'import ; `navigation.py` égal octet pour octet à celui de `chantier/antifer` ; `git diff chantier/antifer -- outils/monde_s57/squelette.py` et `git diff chantier/seine -- outils/monde_s57/squelette.py` relus : rien de perdu d'aucun côté.
- `config/zones/le_havre.toml`, `port_2000.toml` et leurs maîtres : inchangés face à adfc4a3 (`git diff --stat adfc4a3 -- config/zones/le_havre.toml config/zones/port_2000.toml maitres/le_havre maitres/port_2000` vide).

**Tu ne lances aucun outil de la chaîne** (`exporteur`, `derives`, `fonds`, `generer`, `recette`…) : l'orchestrateur rejouera lui-même l'export du Havre et de Port 2000 et comparera les cellules aux octets de l'édition 3.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord.md`, 60 lignes au plus : les trois commits de fusion (empreinte, message), chaque conflit rencontré et sa résolution (lignes), la sortie des contrôles, ce qui est douteux ou non vérifié, puis les références (documents utilisés, documents utiles). Ta réponse finale : huit lignes au plus.
