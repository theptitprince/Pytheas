<!-- ETDEL © 2026 — journal de la tâche morfac_controle (agent monde_3d), le 02/12/2026 -->
# morfac_controle : fait

- `outils/monde_3d/monde.py` : `preparer` garde `S["catmor"]` {id_monde: CATMOR du maître} ; `cle_catmor` (7 d'abord, sinon le premier, comme `generer.rayons`) ; `controler_ouvrages` compare au mm les CATMOR 1 et 2, au centre à 1 cm les autres, par la règle du CATMOR, sans repli ; `controler_rayons` (nouveau, appelé après `controler_ouvrages` dans `--controle`) : rayon mesuré = `RAYONS_CATMOR` (`RAYON_PIEU` sans entrée) à 1 mm, coffre 7 dans `flottants.glb` seul.
- Rejeu sur les tuiles écrites de build\monde (zone embouchure_seine, 272 tuiles de 15 et 13), `preparer` réel puis les vraies fonctions, rien reconstruit : rayons 78 MORFAC {1: 46, 3: 1, 5: 30, 7: 1} ; ouvrages : 378 au mm, MORFAC {1 mm LHV 31 ; 3 centre PDM 1 ; 5 centre LHV 30 ; 7 centre PDM 1}, centre au pire 2,16e-05 m.
