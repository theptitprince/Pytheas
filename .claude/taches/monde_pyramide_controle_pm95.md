Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_recette` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_recette.md`). **Contrôle en lecture seule** : tu ne modifies aucun fichier du dépôt `D:\CLAUDE_CODE\_SIMU\chantiers\3D` ni de `chantiers\pyramide`, rien sous `build/`, aucun commit. Scripts et sorties dans ton scratchpad ; une capture au plus dans `D:\CLAUDE_CODE\_SIMU\captures\monde_pyramide\`.

Lis d'abord les comptes rendus `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_base_hors_contours.md` et `monde_pyramide_toile.md` (scripts de mesure dans `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\2019d350-6900-4e98-bde0-12f06637eeaa\scratchpad\toile\`, grilles d'avant la toile dans `toile\avant\`), et dans `docs/30_monde.md` le § 7.5.2 (règle 5, bassins) et le § 7.12.1.

## Questions, chacune chiffrée par un calcul refait
1. **Plans d'eau de la base à la PM95.** La base pose ses plans d'eau intérieurs (bassins sans maître) à la PM95 (3,15 m NM), et sa carte les dessine en estran (DRVAL1 −8,2). Pour chacun de ces trois ensembles, dis combien de mailles ont leur maille de 25 m de la base **exactement** à la PM95 (float32 et float64) : (a) les 15 mailles de 13 que la recette relève (`build/recette/manche/`, carte plus profonde que le fond, 1,35 m au plus) ; (b) les côtés du bord de la toile à marche < −3 m (170) ; (c) les 60 nœuds de 15 et 93 de 13 que la toile porte au-dessus de la PM95. Si c'est le cas, dis si `grilles._base` (bilinéaire « eau seule ») et `derives` (carte de la base) classent une maille à la PM95 de façon différente (eau ou terre), avec les lignes.
2. **Bassins des 16 tuiles de 15 retirées** (Vauban, Vétillart, Henry Deschênes, Honfleur…) : par bassin, la profondeur que le moteur lit aujourd'hui (`BathymetrieNiveaux` de `chantiers\pyramide`, `PYTHONPATH` sur ce chantier, monde de `chantiers\pyramide\monde\manche`, version 7810c7dbca9a) en un ou deux points au milieu, et ce qu'il lisait avant (grilles d'avant la toile, ou `build/monde` d'avant si tu le retrouves, sinon le MNT du maître au même point). Sont-ils devenus des étendues sèches à la PM95 ?
3. **Mailles de 13 à cheval sur un contour** : parmi les 204 côtés > 1 m restant au 13 après la toile, combien ne sont ni sous une tuile de 15 écrite ni dans la classe PM95, et sur quel contour de maître.

Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D` ; `D:\CLAUDE_CODE\_SIMU\Pytheas\.venv\Scripts\python.exe` pour le moteur.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_controle_pm95.md`, 30 lignes au plus : réponse chiffrée à chaque question, lignes de code en cause, douteux, références. Ta réponse finale : huit lignes au plus.
