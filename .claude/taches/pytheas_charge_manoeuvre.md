<!-- ETDEL © 2026 — tâche : Pytheas, prise de charge en mode manœuvre et urgence du mode combiné (pas variable) -->
Tâche (agent propulsion), suite du diagnostic `.claude/taches/journal/pytheas_pas_lent.md` (lis-le en entier). Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\charge_manoeuvre` (branche `chantier/charge_manoeuvre`, base main 8f1ef1f). Tu tournes sans personne pour te répondre : ne pose aucune question, décide, note tes choix.

**Décision d'ETDEL (15/11/2026)** : « ok comme tu proposes » sur les trois points du diagnostic, sans mesure de bord (sa réponse : pas de mesure du temps de course ni de la prise de charge).

## Ce qui est voulu
1. **Mode manœuvre** (`pas_variable_dynamique`) : le programme de charge (montée lente 60 → 100 % en 7 min 30, MAN 48/60CR) ne s'applique plus ; seuls restent le limiteur de charge (pas rogné, § 5.4, décision du 11/11/2026) et, au plus, la pente d'urgence de la fiche (10 → 100 % en 1 min). Choisis et justifie : pente d'urgence toujours en manœuvre, ou aucune pente (la note J4 § 5.1 et la décision du 11/11 « vitesse hydraulique seule en manœuvre » sont les références) ; dis lequel tu retiens et pourquoi. Le mode combiné garde son programme.
2. **Mode combiné, urgence** : reconnue sur une course du levier de ≥ +0,5 à ≤ −0,5 faite en quelques secondes (levier glissé au conning, ordres intermédiaires), plus seulement sur un ordre unique. Fenêtre de temps : source ou `# ESTIME` avec méthode. État dans `EtatNavire` (contrat § 4.5), déterministe.
3. **Commentaire périmé** de `navires/ferry_eflexer/navire.toml` (« butée avant → butée arrière en 23 s ») corrigé : 28,5 s avec le pas arrière à −1,0. Ne change pas 0,08 P/D/s.

Ne retouche aucun coefficient publié ni aucune valeur ESTIME existante autre que ce que la décision change (règle 1). Le couple au pas nul (25 % de la puissance, signalé dans le diagnostic) est hors de cette tâche : note-le seulement.

## Vérification
Tests de propulsion (dans `D:\CLAUDE_CODE\_SIMU\Pytheas\tests\propulsion`, lancés de façon qu'ils importent le code du chantier : vérifie-le) et reste des tests, mis à jour là où la décision change le comportement attendu ; déterminisme et pureté. Banc E-Flexer avant/après (`--essais modes`, E4-7, E4-10, E4-13, point fixe, giration), sorties dans `%TEMP%` ; navires estimés « bi » (Barfleur, Pride of Kent, Côte d'Opale, Coraggio) : arrêt et marche arrière. Relevés de montée en allure 0 → +100 % en manœuvre depuis l'arrêt et depuis 10 nœuds, comme dans le diagnostic. Aucun processus sur le port 47300 ; n'arrête aucun processus que tu n'as pas lancé.

## Règles
En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; source citée ou `# ESTIME` ; aucune mention de l'outil de développement ; aucun commit ; aucun téléchargement. Ce qui sort de ton périmètre (registre, § 5.4 et § 5.13 des consignes, critères du banc) : proposé dans le rapport, l'agent principal ou l'agent validation l'écrit.

## Rapport
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\pytheas_charge_manoeuvre.md`, rendu aussi en réponse, court : fichiers, choix, relevés avant → après, critères du banc qui changent, ce qui revient aux autres agents ; références à la fin.
