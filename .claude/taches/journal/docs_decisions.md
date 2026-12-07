# Rapport — décisions d'ETDEL du 10/11/2026 portées dans les consignes

- **00** : § 3 (extras `serveur`, `outils`, `banc`, `dev`, `construction` ; ligne « Passerelle Gnomon » retirée ; langue : tout ce qui est à bord en anglais), § 4.5 (`--sans-module`, au lancement seulement), § 4.6 (extras, `passerelle_gnomon\` retiré), § 4.7 (libellés). À faire retirés : 0.26.0 Pillow, section 0.44.0.
- **10** : § 5.2 (couplage embardée-roulis : KVLCC2 −4,6 %, ferries +5,4 et +8,2 %), § 5.4 (survitesse), § 5.6 (renvoi À faire retiré), § 5.9 (facteurs bornés au domaine publié, Taimuri 2020), § 5.10 (déplacement hors pause fait), § 5.13 (spirale ; E4-10 en 28,5 s ±10 %, navire libre ; écart consigné E4-10 à 89,3 % retiré, résorbé selon `propulsion_conformite`). Q5 (spirale) retirée ; la résistance en marche arrière devient la Q5, avec son défaut. « 1 250 kN » : présent nulle part (docs, `CLAUDE.md`, fiche, code).
- **10, À faire** : ajoutés en 0.26.0 survitesse, E4-10 à refaire, spirale ; petits fonds des chalutiers et de l'élancé complétés. Retirés : résistance en arrière (devenue Q5), propulseurs alimentés dès une ligne, rapports du banc dans `enregistrements/rapports`, 0.29.0 déplacement hors pause.
- **20** : § 6.6 (cadences sur l'heure du serveur, une phrase au plus par publication, ×20 → 2 s), § 6.8 (`nl95` retiré des rôles proposés ; décisions des Q5, Q6, Q7 et Q11 ; ALARM, ACK, POWER), § 6.9 (HAND, AUTO, OFF HDG, ENTER ; gain et contre-barre réglés à la création), § 6.10. Questions retirées : 1, 5, 6, 7, 11 ; les autres renumérotées 1 à 9, renvois corrigés. À faire 0.31.0 : la ligne DS-80 devient « libellés de bord en anglais » (conning, onglets, appareils et menus).
- **40** : § 8.3 (`peche_chalutier`, B 7,0 m à la flottaison), § 8.5 (modèles reçus et consoles sur le serveur seul), § 8.7 (mât ajouté sur un pont dégagé, annexe I 2 f i ; décisions des Q7 et Q8). Questions retirées : 6, 7, 8. À faire ajouté : 0.29.0, modèles et consoles demandés au serveur.
- **50** : § 9.2 (attente au dernier point : le navire reste arrêté), § 9.3 (feu de mât pour le chalutier seul, règle 26 b), § 10.2 (un seul poste instructeur actif, plusieurs écrans et vues plus tard), § 11.1 (`--sans-module`), § 11.6, § 11.11 (taille saisie en secours, taille de la fenêtre), § 11.9 (titres d'onglets en anglais, RPM, COMMAND, STBD, ALL OFF), § 11.12 (COMMAND). Questions retirées : 1, 3, 4, 6, 14 ; les autres renumérotées 1 à 13, renvois corrigés dans 10, 20 et 90.
- **50, À faire retirés** : 0.26.0 fin de route par défaut et feu de mât de pêche (`trafic_fin_route_feux`) ; 0.29.0 « déplacement hors pause (refusé dans `salle.py`) » (`serveur_suites`, `phileas_suites`).
- **90** : renvoi Gnomon (question 8) ; À faire 0.44.0 retiré (extra `gnomon` absent de `CLAUDE.md`).
- **CLAUDE.md** : installation `.[serveur,outils,banc,dev,construction]` ; `[--sans-module <module>]` sur la ligne du serveur seul ; convention de langue alignée sur le § 3.

**Mes choix**
- Les noms d'onglets en français restent ceux de la doc (Conduite…) ; leur titre anglais est donné entre parenthèses (CONNING, ECHO SOUNDER, AUTOPILOT, LIGHTS, SIGNALS, VIEW, ANCHOR, MOORING).
- Libellés anglais retenus : HAND/AUTO, OFF HDG, ENTER, ALARM/ACK/POWER, RPM, COMMAND, « 30° STBD ».

**Lignes gardées faute de preuve**
- 10 : machine du Marco Polo et de l'élancé (limiteur corrigé, 90 % du régime non mesuré), lancements alternés (E4-8 donne encore 5 sur 12), tests de la physique (`tests_serveur` a échoué : clé API).
- 50 : statut du trafic à la création, livrée modifiable en place.

**Pas su placer**
- 50, Q2 (fin de route) : le code l'applique et le § 9.2 le dit, mais elle n'est pas dans tes décisions, donc je l'ai gardée.
- Côté code, aucune ligne d'À faire n'a été ouverte pour : `reseau.py` qui passe encore `Flux(periode)`, et `etat.json` écrit avec `--sans-journaux`.

Références — utilisés : `.claude/taches/docs_decisions.md` ; `docs/00` à `90` ; journaux du 10/11/2026 (hors `monde_*`) ; `Pytheas/pyproject.toml`. Utiles : RIPAM, règle 26 et annexe I ; OMI MSC/Circ.1053.
