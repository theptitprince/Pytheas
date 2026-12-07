Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md`, puis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` les § 7.5.1, 7.5.2, 7.10.1, 7.12.1 (« Grilles du relief et des fonds ») et la question ouverte 27 (pas le document entier), les comptes rendus `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_recette.md` (le constat), `monde_pyramide_grilles.md` et `monde_pyramide_pas.md` (la règle des grilles et les pas validés par ETDEL). Tu travailles pour l'orchestrateur du monde dans `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (dépôt Monde, branche `chantier/3D`, ef61a3e).

## C'est une étude : tu ne modifies rien
Aucun fichier du dépôt, aucune sortie de `build/`, aucun commit, aucun téléchargement. Tes scripts et tes sorties vont dans ton scratchpad ; `build/monde/` (version f7d9cb5e1754) et les maîtres sont lus seulement. Tu peux importer les outils du dépôt (`grilles.py`, `recette.py`, `pyramide.py`…) pour recalculer, sans rien écrire sous `build/`.

## Le constat
La recette du monde (`python -m outils.monde_recette.recette --monde`, `build/recette/manche/`) est NON CONFORME sur un seul contrôle : hors des contours des maîtres, la carte de la base `XX3SEINE` (tirée du MNT de la base à 25 m) est plus profonde que le fond du monde sur 5 294 mailles de 25 m (niveau qui répond : 9 : 4 882 ; 11 : 243 ; 13 : 161 ; 15 : 8 ; jusqu'à 91 m), dont 3 032 émergées au monde là où la carte montre de l'eau, et sur 2 298 et 2 888 points d'isobathe. Face au MNT de la base lui-même : aucune. Cause dite par la recette : la règle d'agrégation des grilles des niveaux 13, 11 et 9 (§ 7.12.1 : la majorité décide terre ou eau, moyenne du côté retenu) et, aux niveaux 13 et 15, le MNT d'un maître hors de son contour face à la carte de la base (question 27).

## La décision d'ETDEL (nuit du 17 au 18/11/2026)
**La règle « carte jamais plus profonde que le fond » vaut partout, niveaux 9 et 11 compris.** Il faut donc corriger ce qui produit l'écart, pas le tolérer. Avant de coder, ETDEL doit pouvoir choisir sur des chiffres.

## Ce que l'étude doit rendre
1. **Le constat refait par toi**, indépendamment de la recette : mêmes comptes, par niveau, et où ils sont (une carte de situation en PNG dans `D:\CLAUDE_CODE\_SIMU\captures\monde_pyramide\`, nom parlant). Dis si le fond lu comme le moteur (bilinéaire entre centres de mailles, `BathymetrieNiveaux`, le niveau le plus fin dont les quatre nœuds existent) change les comptes par rapport au fond lu à la maille (ce que fait la recette).
2. **Les variantes chiffrées**, recalculées dans le scratchpad sur les mêmes données. Au moins :
   - A. la règle d'aujourd'hui (repère) ;
   - B. aux niveaux 13, 11 et 9, une maille est en eau dès qu'une de ses sous-mailles l'est ; valeur : moyenne des sous-mailles en eau ;
   - C. comme B, valeur : la sous-maille la plus profonde ;
   - D. la carte suit la grille : les fonds de la cellule de la base (dérivés de bande 3) tirés de la grille du niveau qui répond au moteur, au lieu du MNT à 25 m ;
   - E. le moteur lit la base à son pas d'origine (25 m) là où aucun niveau plus fin n'existe (poids en Mo, effet sur le contrat et sur les pas validés par ETDEL : 200, 50, 10 et 5 m) ;
   - toute autre variante que tu juges meilleure, ou une combinaison.
   Pour chacune : violations restantes de la règle (mailles et points d'isobathe, par niveau, lecture à la maille et lecture bilinéaire du moteur) ; **ce qu'elle coûte au réalisme** : hauts-fonds et bancs découvrants qui disparaissent ou s'approfondissent (surface et nombre où le monde devient plus profond que le MNT de la base de plus de 1 m et de plus de 5 m ; bancs découvrants rendus navigables), déplacement du trait de côte (terre devenue eau, eau devenue terre, en hectares et en mètres au plus), effet sur le terrain affiché (`terrain.glb` est construit sur les mêmes grilles : dis si la variante ronge la côte dans la vue 3D et s'il faut séparer la grille du moteur de celle du terrain) ; ce qu'elle change au contrat (§ 7.12.1), aux outils (`grilles.py`, `derives`, `exporteur`, moteur de Pytheas) et à la production (durée, fichiers, cellule de la base à rééditer ou non).
3. **Le raccord aux niveaux 13 et 15** (169 mailles : Seine vers 618 300 / 465 700, plage du Havre vers 603 080 / 472 890) : cause exacte, et une ou deux façons de le régler, chiffrées de même ; dis si cela règle aussi la question 27 ou seulement ce contrôle.
4. **Ta recommandation**, en une phrase, avec ce qu'elle laisse d'écart et ce qu'elle coûte ; puis la liste des choix qui reviennent à ETDEL.

Rien n'est inventé : chaque chiffre vient d'un calcul refait, dont tu donnes la commande ou le script (chemin dans le scratchpad). Si une variante ne peut pas être chiffrée, dis pourquoi.

Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis `chantiers\3D`.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_fonds_base_etude.md`, 70 lignes au plus : le constat refait, un tableau des variantes (une ligne par variante : violations restantes, coût au réalisme, ce qu'elle change), le raccord, la recommandation, les choix d'ETDEL, ce qui est douteux ou non vérifié, puis les références (documents utilisés, documents utiles). Ta réponse finale : douze lignes au plus.
