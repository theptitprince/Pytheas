Règle ponytail ultra : fais le plus petit changement complet ; réutilise d'abord ce qui existe ; n'ajoute rien qui n'est pas demandé ; conteste toute partie injustifiée avant de la faire ; ton compte rendu finit par ce qui n'a pas été fait ou pas vérifié.
Règles et décisions appliquées à la lettre, sans cas particulier. Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle et note tes choix.

Tu es l'agent `environnement` de Pytheas (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\environnement.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\maree_cout`, branche `chantier/maree_cout` (depuis `main` 20418bf, ouverte par l'orchestrateur avec `nouveau_chantier.bat`). Python : `D:\CLAUDE_CODE\_SIMU\Pytheas\.venv\Scripts\python.exe` avec `PYTHONPATH` sur la copie ; vérifie que `pytheas.__file__` pointe dans la copie.

## Constat (session radar, 25/11/2026)
Serveur seul sur le monde `manche` : pas moyen 0,92 ms à marée fixe, 3,5 ms avec la marée du monde, retard max 20 ms. 87 % dans `MareeMonde.evaluer` (`pytheas/serveur/environnement/maree_monde.py`), appelée sans `reperes` par `champs.py` (`_calculer`, efforts ; `hauteurs_points` via `flux.py`). À chaque appel, `poids_zone_points` (`champs.py`) refait le test point-dans-zone de chaque masque et plan d'eau sur tous leurs sommets (`np.roll` : 58 % du temps propre), puis `bilineaire` (19 %).

## But
Réduire ce coût **au bit près** :
1. **Préfiltre par boîte englobante** dans `poids_zone_points` (ou juste avant, au seul endroit qui sert les deux appels) : les points hors de la boîte du polygone reçoivent 0 sans calcul ; les autres passent par le calcul actuel, inchangé, sur le sous-ensemble. Un point hors de la boîte est dehors au sens pair-impair actuel (aucun côté coupé à sa gauche), et le poids est nul dehors quelle que soit la bordure : vérifie ce raisonnement sur le code et dis-le en une ligne de commentaire. Attention aux bornes : comparaison qui garde dans le calcul tout point sur le bord de la boîte.
   Le bit près sur un sous-ensemble n'est pas garanti par principe avec numpy (chemins vectorisés selon la longueur) : seuls le test `array_equal` sur les géométries réelles de `manche` et le rejeu font foi. **Un écart d'un seul bit : arrêt, rien de commité, compte rendu** (aucune tolérance).
2. Boîte (et les sommets décalés de `np.roll` seulement si le diff en sort plus court ; sinon la boîte seule) calculée **une fois à la construction** de la géométrie, champ immuable de `GeometrieZone` ou du plan/masque (donnée dérivée du contour, comme le contour lui-même), jamais un cache rempli au fil des appels (règle 5 : rien dans `self` qui dépende de l'ordre des appels).
3. Rien d'autre sauf si la mesure montre que le préfiltre ne suffit pas (pas moyen avec marée du monde encore au-dessus de 1,5 ms) : alors propose dans ton compte rendu, sans le coder.

## Preuves
- Test d'égalité stricte (`np.array_equal`, pas d'`allclose`) avec et sans préfiltre, sur des points dedans, dehors, sur les bords de la boîte et sur les sommets, pour une bordure nulle et non nulle, sur une géométrie fabriquée et sur les plans et masques réels de `manche` s'ils sont présents (sauter proprement sinon). Dans `tests/` (forme des tests existants de `champs` ou `maree_monde`).
- Rejeu au bit près d'une session journalisée sur `manche` avec la marée du monde (`python -m pytheas.outils.rejouer`), enregistrée **avant** le changement et rejouée **après** : identique.
- Suite rapide : copie `Pytheas\tests` dans la copie si besoin, puis `PYTHONPATH=<copie> PYTHONIOENCODING=utf-8 python -m pytest -m "not lent" -q -p no:cacheprovider` ; échec connu : `test_monde_carte_radar.py::test_bati_du_radar_sur_les_emprises_des_buisgl[manche]`. Le monde `manche` doit être présent dans la copie (`monde\manche`), sinon des tests sautent : copie-le de `Pytheas\monde\manche` ou des `chantiers\pyramide\monde\manche` (dis lequel).

## Mesure
Serveur seul (`python -m pytheas.serveur --scenario <un scénario manche avec maree_coefficient> --duree 60`), avant et après : pas moyen et retard max (avec ce que le serveur journalise déjà ; sinon un profil `cProfile` de 60 s), charge du PC notée (autres processus lourds). Donne le nombre de masques et de plans d'eau de `manche`, leurs sommets, et la part efforts / publication (`champs._calculer` contre `hauteurs_points`).

## Limites
Fichiers : `pytheas/serveur/environnement/champs.py`, `maree_monde.py`, le test neuf. Ni protocole, ni Phileas, ni `docs/`, ni processus radar (qui garde ses `reperes`). N'arrête que tes propres processus. Aucune cabine.

## Commit
Sur `chantier/maree_cout` : identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message « Pytheas, travail en cours vers 0.29.0 — marée du monde : préfiltre par boîte englobante des masques et plans d'eau, au bit près » ; en-tête ETDEL sur le fichier neuf ; aucune mention de l'outil de développement, aucune ligne Co-Authored-By.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\pytheas_maree_cout.md`, 20 lignes au plus : mesures avant/après, preuves, terminé par ce qui n'a pas été fait ou vérifié, puis les références. Réponse finale : trois lignes, avec le commit.
