<!-- ETDEL © 2026 — tâche bati_eau (agent monde_3d) -->
# Bâti au bord de l'eau : sol pris sur la partie à terre, avec seuil

Lis d'abord le cadre : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_cadre_30_11.md`. Ta copie : `chantiers\bati_eau`, branche `chantier/bati_eau`.

## Constat
L'étude est déjà faite : vues `captures\monde_tuiles\bati_bord_eau_*.png`, et ses scripts dans `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\587598b7-da53-4337-8831-51227bc84e4a\scratchpad\` (`vue.py`, `mesure.py`, `ana.py`, `ana2.py`, `rec2.pkl`). Le bâtiment est posé au plus bas du sol 3D le long de tout son pied (`bati.construire`, `plus_bas`, bati.py:354 du code de 3D). Une emprise qui déborde sur l'eau descend donc jusqu'au fond, par exemple RPJ-BUISGL-3239.

Le remède étroit, plus bas pris sur la seule partie à terre, corrige 3239 mais suspend au-dessus de l'eau PDM-BUISGL-15769 (99 % du pied en eau). La proposition est donc : partie à terre seulement si l'eau couvre au plus 50 % du pied, sinon la règle actuelle. Le seuil est ESTIME.

## À faire
1. Code cette règle dans le `bati.py` qui contient `construire` (retrouve-le, et retrouve `plus_bas`). Le seuil de 50 % est marqué `# ESTIME`, avec sa méthode : vues de 3239, 15769, 15846 et LHV-BUISGL-8544.
2. Essai : une emprise à 20 % d'eau est posée sur la terre ; une emprise à 99 % d'eau garde le fond.
3. Preuve : les .glb de bâti des zones fines de ta copie (le_havre, port_2000, havre_bassins, seine_estuaire, antifer), rejoués par l'outil sur les seules tuiles de bâti, hors de toute chaîne lourde. Liste des bâtiments changés avec leur sol avant et après ; tous les autres aux mêmes octets.
4. Vues avant/après, à 30 m de hauteur, de 3 bâtiments changés et de 15769 : `captures\monde_tuiles\bati_eau_*.png`.
seine_aval n'est pas dans ta copie : dis seulement ce qui y changerait d'après l'étude (RPJ-*).
