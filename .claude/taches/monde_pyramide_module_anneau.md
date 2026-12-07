Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md`, puis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` le § 7.5.2, la tâche `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_pyramide_module.md` et son compte rendu `journal\monde_pyramide_module.md`. Tu travailles pour l'orchestrateur du monde dans `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (dépôt Monde, branche `chantier/3D`).

## But : l'anneau au plus juste dans `outils/monde_3d/pyramide.py`
Le module rendu prend l'anneau sur les voisines des parents (27 tuiles de 13 pour les deux ports). L'orchestrateur retient l'anneau au plus juste, celui de l'étude : il tient la règle 2 du § 7.5.2 avec moins de tuiles. **Tu ne modifies que `outils/monde_3d/pyramide.py`** (et ton compte rendu) : aucun autre fichier, aucun commit, aucun téléchargement, aucun outil de la chaîne lancé.

1. `zone_fine(contours_15, contours_13=())` :
   - niveau 15 : les tuiles des contours donnés (inchangé) ;
   - niveau 13 : les tuiles des `contours_13`, plus, pour chaque tuile de 15, la tuile de 13 qui porte chacune de ses huit voisines de niveau 15 (donc aussi son propre parent) ;
   - niveau 11 : pour chaque tuile de 13, la tuile de 11 qui porte chacune de ses huit voisines de niveau 13 ;
   - niveau 9 : les parents des tuiles de 11 (tuiles porteuses, sans anneau).
2. Ligne de commande : option répétable `--zone-13 <zone>` (contour de la fiche pris au niveau 13), à côté de `--zone`.
3. `controle_ecart` et l'autocontrôle `--controle` suivent : garde tous les contrôles existants, et ajoute les valeurs de référence ci-dessous, calculées à part par l'orchestrateur (échantillonnage au pas de 10 m ; si ton calcul par intersection trouve une tuile de plus, dis laquelle et pourquoi, sans tordre le module).
   - Deux ports (`le_havre`, `port_2000` au 15) : 80 tuiles de 15 ; **17 de 13** (y2795 : 4096-4098 ; y2796 : 4096-4100 ; y2797 : 4096-4100 ; y2798 : 4097-4100) ; **6 de 11** (y698 : 1023-1025 ; y699 : 1023-1025) ; **2 de 9** (`9/255/174`, `9/256/174`).
   - Deux ports au 15 et `seine_estuaire` au 13 : **20 de 13** (y2795 : 4096-4098 ; y2796 : 4096-4100 ; y2797 : 4096-4100 et 4102 ; y2798 : 4097-4102) ; 6 de 11 ; 2 de 9. L'estuaire seul couvre au 13 : y2797 : 4098-4100 et 4102 ; y2798 : 4098-4102.
   - Règle 2 sans manquement dans les deux cas ; deux lancements de suite, même sortie octet pour octet.
4. Mets à jour la docstring du module (sens de l'anneau) ; rien d'autre ne change.

Lance toi-même `--controle`, puis `python -m outils.monde_3d.pyramide --zone le_havre --zone port_2000 --zone-13 seine_estuaire`, et donne leur sortie réelle (Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis `chantiers\3D`).

## Compte rendu
À la suite de `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_module.md`, une section « Anneau au plus juste (17/11/2026) », 20 lignes au plus : ce qui a changé, la sortie des contrôles, ce qui est douteux. Ta réponse finale : six lignes au plus.
