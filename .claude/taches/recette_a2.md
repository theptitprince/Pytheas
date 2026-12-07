<!-- ETDEL © 2026 — tâche de recette A2 : portes d'écluse et poste instructeur sur main -->
Tu tournes sans personne pour te répondre. Lis d'abord `.claude\taches\recette_commun.md`, `docs\50_postes.md` § 9 et § 10.2, `journal\clic_glisse_navires.md`, `journal\instructeur_clic_echap_liste.md`, les journaux des portes (`grep -il "porte" .claude\taches\journal\*.md`, surtout portes et portes_banc) et de la reprise d'écran (`reprise_*`). Ports : 47960/47961.

## Points (poste instructeur de la copie Phileas piloté par `--script`, serveur de la copie sur `manche`, ou la zone où sont les portes)
2. **Portes d'écluse** : forçage d'une porte au poste instructeur (ouverte/fermée), tracé de la porte forcée ; contact d'un navire contre une porte fermée (événement serveur, arrêt) ; feux de l'écluse (état publié, ce qui s'en voit).
3. **Poste instructeur** : clic qui choisit et glissé qui déplace un navire (cap et vitesse gardés) ; trafic : route, vitesse, arrêt, état « à quai » ; navire joué en attente de cabine (aucune cabine connectée) ; poste sans clé ; reprise de l'écran à la reconnexion (poste fermé puis relancé, au-delà et en deçà de 5 s) ; Échap ; liste du trafic.

Journal : `journal\recette_a2.md`. Compte rendu court au retour : verdict par point, défauts avec cause et chiffre.
