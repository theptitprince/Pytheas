<!-- ETDEL © 2026 — tâche covr (agent monde_s57) -->
# M_COVR : recouvrement nul au nœud de quatre fenêtres

Lis d'abord le cadre : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_cadre_30_11.md`. Ta copie : `chantiers\covr`, branche `chantier/covr`.

## Constat (voie est, journal `.claude\taches\journal\monde_angl_est_suites.md`)
Les M_COVR de XX3DOVER et de XX3OPALE se recouvrent de 81,9 m², soit 7 mm sur 12 km le long de 1,40625° E. La règle est un recouvrement nul.

La cause est au nœud des quatre fenêtres : `sud` vaut 50,7364552 pour base_douvres et base_large_berck, et 50,7364551 pour base_opale et base_opale_sud. Le bord commun tombe sur le seuil d'arrondi au 1e-7°. Retoucher un coin déplace l'écart vers une autre paire.

Script de mesure de la voie est : `angl_est\suites\covr2.py`, dans son scratchpad. Cherche-le sous `C:\Users\Etienne\AppData\Local\Temp\claude\`.

## À faire
1. Trouve où se forme la valeur de `sud` de chaque fiche (Lambert converti en WGS84 ? saisie ?) et où l'exporteur arrondit le M_COVR.
2. Remède dans l'outil commun, valable pour tout bord partagé : par exemple, un bord commun calculé une seule fois et partagé par les fenêtres qui le portent, ou une mise à la grille au 1e-7° identique de part et d'autre. Pas de retouche d'une fiche pour ce cas.
3. Essai : deux fenêtres dont le bord commun tombe sur le seuil d'arrondi sortent sans recouvrement ni trou.
4. Essai court sur les quatre fenêtres du nœud : exporteur des seules cellules DOVER, OPALE, OPSUD et LBERK, puis mesure du recouvrement (0 attendu, et aucun trou). La preuve sur toutes les cellules attend mon signal.
