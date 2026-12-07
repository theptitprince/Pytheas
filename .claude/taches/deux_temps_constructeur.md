<!-- ETDEL © 2026 — tâche : deux-temps en manœuvre, étape 2 : montée en allure d'après les temps du constructeur -->
Tu tournes sans personne pour te répondre : en cas de doute, prends le défaut le plus simple, note-le dans ton compte rendu et continue. Ne commite rien, ne fusionne rien, n'ouvre aucune fenêtre sur l'écran.

Agent : `propulsion`. Lis ta définition, `CLAUDE.md`, `docs/00_cadre.md` (§ 4.5, § 4.8), `docs/90_organisation.md`, dans `docs/10_physique.md` le § 5.4 « Machines » et l'« À faire » 0.30.0 ; la note `docs/recherches/rtflex_manoeuvre.md` en entier ; ton relevé `.claude\taches\journal\deux_temps_releve.md` en entier.

## Décision d'ETDEL (17/11/2026)
« Prends les temps du constructeur pour le deux-temps. » La source est le tableau 5-2 des manuels d'installation RT-flex de WinGD (note `rtflex_manoeuvre.md`) : rien pour Dead slow (25 à 35 % du régime nominal) et Slow (35 à 45 %), 0,1 min pour Half (45 à 55 %), 0,5 min pour Full de manœuvre (60 à 70 %) ; au-dessus, programme de charge ; une baisse de charge peut se faire en moitié moins de temps.

## Ce qui est fixé (décisions d'ETDEL du 17/11/2026, confirmées par lui)
- **Par le régime, pas par le nom du cran** : le tableau du constructeur est donné en plages de régime ; il s'applique au régime ordonné en pourcentage du régime nominal du navire, quels que soient les noms de ses crans (ton relevé : Lentement du KVLCC2 est à 49 %, Demi à 67 %, En avant toute à 94 %).
- **Le programme de charge commence à la sortie de la plage de manœuvre** (70 % du régime nominal), comme le dit le manuel, et plus à 90 % du MCR ; sa durée reste celle de la fiche du navire tant qu'une source ne dit pas mieux (ne la change pas ; dis ce que donne la montée de 70 % à 100 % avec elle et ce que donnent les durées du manuel, 15 et 32 min pour le RT-flex58T-E, sans les appliquer).
- La stabilisation de 7 s après le lancement, le régulateur, le limiteur de couple et l'inertie ne changent pas : ce ne sont pas des temps du constructeur de cette source.

## Travail, copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\deux_temps` (branche `chantier/deux_temps`, Python du `.venv` du chantier)
1. `pytheas/serveur/physique/machine.py`, type `deux_temps_reversible` : la consigne de régime ne passe plus par le filtre du premier ordre de 50 s dans la plage de manœuvre ; elle suit les temps du constructeur par plage de régime (rien jusqu'à 45 % du nominal ; la plage de Half parcourue en 6 s ; celle de Full de manœuvre en 30 s ; descente en moitié moins de temps ; mêmes plages en arrière, figure 5-5). Écris dans le compte rendu, **avant de coder**, la loi exacte que tu retiens (pentes en tr/min par seconde, traitement de l'intervalle de 55 à 60 % que le tableau ne couvre pas, raccord au programme de charge), avec ce que le manuel dit et ce que tu en déduis (`# ESTIME` et sa méthode pour chaque déduction). Le plus petit changement : une loi, ses paramètres dans la fiche, pas d'option ni d'ancien mode gardé.
2. Contrat des modules (§ 4.5) : tout état évolutif reste dans `EtatNavire`, fonctions pures, rien dans `self` ; déterminisme et continuité des dérivées au sens du § 4.8 ; pas de `fastmath`.
3. Le plafond du programme de charge ne doit plus retenir la remontée au ralenti après un lancement en avant (ton relevé, « ce qui reste douteux ») : sous son seuil, le programme n'agit pas.
4. Fiches `navires/<id>/navire.toml` des sept navires à deux-temps : la constante de temps de 50 s (`constante_temps_consigne_s`, `ESTIME`) sort ; les paramètres de la loi entrent, avec la source citée en commentaire. Les navires estimés reçoivent leur machine d'`pytheas/outils/estimer_navire.py` (périmètre de l'agent `navires` : autorisation donnée pour les seules lignes qui écrivent ces paramètres), sinon une estimation refaite remettrait l'ancienne valeur ; vérifie-le.
5. Tests de ton périmètre (`tests/` n'est pas suivi par git : copie dans le chantier ceux de `D:\CLAUDE_CODE\_SIMU\Pytheas\tests` qui touchent la machine, modifie-les là, liste-les) : ceux qui portaient sur le filtre de 50 s sont refaits sur la nouvelle loi (signes, continuité, temps par plage, descente, arrière) ; sauvegarde et restauration de l'état au bit près (§ 4.5).
6. Refais ton relevé (`tests\releve_deux_temps.py 1 2 3 4`) et donne, pour chaque ligne des tableaux, l'avant et l'après.

## Interdits
Aucun coefficient publié retouché ; rien réglé « à l'œil » ; pas de retouche du banc d'essais (`pytheas/banc_essais/` est à l'agent `validation`, qui passera après toi, indépendamment) : si un essai du banc dépend du filtre de 50 s, signale-le sans le modifier. Pas de `git stash`.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\deux_temps_constructeur.md` : la loi retenue et ses sources, fichiers et lignes, tableaux avant et après, tests et leur résultat exact, ce que le banc pourrait voir changer, défauts pris, ce qui reste douteux ; références à la fin. Ta réponse finale en reprend l'essentiel.
