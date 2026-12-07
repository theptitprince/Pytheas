Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D` (d04fc8f). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

À lire d'abord :
- `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_manche_tuiles.md` ;
- dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `monde_base_256_174.md` (les trois fenêtres de base produites hier) et `monde_base_par_lot_plan.md` ;
- `docs/30_monde.md` § 7.5.2, § 7.10.1 et § 7.12.1 (grilles, base en bilinéaire « eau seule », toile), et les questions 27 et 34.

## But
La tuile 9/256/174 est couverte par quatre fenêtres de base : `base`, `base_fecamp`, `base_dieppe` et `base_seine_aval`. Les outils du monde n'en lisent qu'une par zone : `grilles.py` (`(nom_base,) = zone["base"]`), et peut-être `monde`, `donnees_moteur` (`fonds_25`) et `recette` (`fonds_du_monde`). Fais-leur lire plusieurs bases, puis produis le monde avec les quatre.

1. **Outils.**
   - La liste `base = [...]` de `config/monde.toml` est lue en entier.
   - En chaque point, la fenêtre qui le contient répond. Les fenêtres sont jointives, sans chevauchement : un chevauchement fait arrêter l'outil.
   - Le contrôle d'empreinte vaut pour chaque base.
   - Garde les règles en place : maître dans son contour, base hors des contours, bilinéaire « eau seule » au 13 et au 15, toile, agrégation au 11 et au 9.
   - Le changement le plus petit qui suffit.
2. **Non-régression.** Avec `base` seule, le monde ressort aux mêmes octets : version 203432b4defc, recette CONFORME 38/38, preuve 27/27. Rejoue-le avant d'ajouter les autres bases.
3. **Les quatre bases.**
   - Mets-les dans `config/monde.toml` pour la tuile 9/256/174.
   - Ajoute les tuiles de 11 et de 9 que cela fait entrer. Le carroyage est donné par `pyramide`, sans rien inventer.
   - Produis : `grilles`, `monde`, `donnees_moteur --monde`, `recette --monde`, `paquet --monde`. Deux passes aux mêmes octets.
   - `base_seine_aval` est toute à terre pour l'instant : la Seine y est sèche, question posée à ETDEL. Dis ce que ça donne.
   - `base_seine_aval` n'a pas de cellule. Si la recette exige une cellule de base partout, borne le contrôle aux fenêtres qui en ont une, et dis-le.
4. **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_256_174\` :
   - la tuile de 9 vue de haut, relief et eau, les quatre fenêtres tracées ;
   - deux coupes à travers les bords communs ;
   - trois vues au plus, nommées comme les plus parlantes.

Ne touche ni aux maîtres, ni aux fiches des bases, ni à `outils/monde_socle/`, ni à `docs/`. Ne recopie rien dans `chantiers\pyramide`. Lance tout en avant-plan. N'écris que dans ta copie, le scratchpad et le dossier des vues. N'arrête que tes propres processus.

**Commit** sur `chantier/3D`, une fois les contrôles passés :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — plusieurs bases par tuile : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ;
- en-tête ETDEL sur tout fichier neuf.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_plusieurs_bases.md`, 20 lignes au plus :
- outils changés, avec leurs lignes ;
- non-régression ;
- version du monde, recette et preuve ;
- tuiles ajoutées ;
- marches aux bords communs (médiane, maximum) ;
- vues ;
- commit.

Termine par les références. Réponse finale : cinq lignes.
