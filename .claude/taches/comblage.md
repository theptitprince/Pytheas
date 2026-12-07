<!-- ETDEL © 2026 — tâche comblage (agent monde_socle) -->
# base_fonds : comblage de mer sur un extrait commun, et fillnodata borné

Lis d'abord le cadre : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_cadre_30_11.md`. Ta copie : `chantiers\comblage`, branche `chantier/comblage`.

## Constats
1. **Classe I** (journaux `monde_diag_253_172.md` § 5-9 et `monde_base_255_171.md`) : le comblé de mer de `base_fonds.main` (`fonds.combler`) dépend du rectangle de chaque fenêtre. Deux fenêtres voisines comblent donc différemment la même maille de la couture.
   - Wight/Poole : 21 mailles, 8,87 cm.
   - Brighton/Hastings (Peacehaven) : 4 mailles, 12 mm.
   Remède noté : combler sur les pixels d'un extrait commun, avant la mise à la grille.
2. **fillnodata non borné** (relevé à l'arrêt d'Opale, journal de la voie est) : le comblage GDAL `fillnodata` de la marge part trop loin et change la terre de Calais à 18 km dans les terres. Trouve où il est appelé dans `base_fonds.py`, mesure jusqu'où il va et borne-le à la fenêtre (ou au liseré).

## À faire
1. Pour chacun : le remède le plus court, dans `outils/monde_socle/base_fonds.py`, avec un essai.
2. Preuve : refais le MNT des fenêtres de ta copie que le changement touche, deux passes aux mêmes octets. Pour chaque fenêtre, donne :
   - l'empreinte avant et après ;
   - le nombre de mailles changées dans la fenêtre et dans la marge, et le plus grand écart ;
   - pour les fenêtres inchangées, la preuve des mêmes octets.
   Rejoue `base_couture` sur Brighton/Hastings : elle doit être égale au bit.
3. Ne reporte pas les empreintes dans les fiches : je les reporterai à la fusion. Donne-les dans ton compte rendu.
