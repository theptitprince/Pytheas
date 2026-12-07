<!-- ETDEL © 2026 — tâche : Pytheas, réponse du pas de l'E-Flexer trop lente et dissymétrique (diagnostic) -->
Tâche (agent propulsion), **diagnostic seulement** : aucune modification de code ni de fiche, aucun commit. Tu tournes sans personne pour te répondre : ne pose aucune question, décide, note tes choix.

**Essai d'ETDEL (15/11/2026)**, E-Flexer `propre` du scénario `essai_eflexer_petits_fonds.toml`, serveur du chantier Pytheas `D:\CLAUDE_CODE\_SIMU\chantiers\ecdis` (c'est ce code qu'il fait tourner), conning de Phileas. Sa capture : deux lignes d'arbre, leviers à −100 % et +100 % (crabe), à environ 21 nœuds :
- ligne bâbord : levier −100 %, pitch −56 %, 173 rpm, 8 249 kW ;
- ligne tribord : levier +100 %, pitch +76 %, 173 rpm, 12 341 kW.

Ses mots : « Toujours même problème… pourquoi on ne s'autorise pas la même puissance des deux côtés ? », puis « ah, la courbe moteur est vraiment trop lente en fait, c'est pour ça ». Il juge que la réponse du pas (et de la charge) au levier est beaucoup trop lente ; c'est ce qui donne la dissymétrie vue à l'instant de la capture.

## Ce qui est voulu
1. Rejoue la situation au banc (ou en serveur seul, sur un autre port que 47300 : ETDEL a un serveur lancé dessus) : E-Flexer en route à ~21 nœuds, mode manœuvre (régime constant, 173 rpm), une ligne passée de 0 ou de +100 % à −100 %, l'autre à +100 %. Relève dans le temps, par ligne : levier, consigne de pas, pas réel, borne du limiteur de charge, puissance, régime.
2. Dis précisément ce qui fixe la vitesse : vitesse hydraulique (`vitesse_pas_P_D_s`, 0,08 P/D/s, ESTIME), programme ou enveloppe de charge, pente d'urgence, limiteur de charge (pas rogné, § 5.4, `fraction_puissance_arriere`), mode combiné ou manœuvre. Combien de secondes de 0 à ±100 % de pas, et de +100 à −100 %, en mode manœuvre et en mode combiné, au point fixe et à 21 nœuds.
3. Dis pourquoi la puissance n'est pas la même des deux côtés à l'équilibre (après la fin du mouvement du pas) : limiteur, fraction arrière (E-Flexer : 1,0), charge à cette vitesse, autre.
4. Sources : ce qui est ESTIME et sur quoi ; ce que disent les références (Berg, Wärtsilä, MAN, Kamewa : temps de course du pas de butée à butée sur un CPP de cette taille, vitesse du programme de charge) et les mesures d'ETDEL déjà notées (`docs/10_physique.md` § 5.4, `docs/recherches/eflexer_pas_symetrique.md`, `j4_arriere_basse_vitesse.md`). Propose ce qu'il faudrait changer et la donnée à demander à ETDEL (temps de course mesuré à bord ?), sans rien changer (règle 1 : ne jamais retoucher un coefficient pour faire passer un essai ; une valeur ESTIME ne change que sur une source ou une mesure d'ETDEL).

## Règles
Aucun fichier modifié hors de ton rapport ; aucun téléchargement ; pas de processus lancé sur le port 47300 ni arrêt d'un processus que tu n'as pas lancé ; sorties de banc dans `%TEMP%`. Charge machine modérée : ETDEL essaie le simulateur pendant ton travail.

## Rapport
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\pytheas_pas_lent.md`, rendu aussi en réponse, court : relevés, cause, sources, proposition, question pour ETDEL avec son défaut ; références à la fin.
