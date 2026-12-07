<!-- ETDEL © 2026 — journal de la recette G3 (balisage, tuiles neuves, coffre et feu flottants) du monde E, 02/12/2026 -->
# Recette G3 du 02/12/2026 : monde E 0fc43c5735c4 (copies `chantiers\recette` main 30db0fe, `recette_phileas` main ba394f4)

Remplace le journal du 29/11 (monde f31e776bc272). `pytheas.__file__` dans `chantiers\recette`. Serveur `python -m pytheas.serveur` ports 47970/47971, **toujours** `--enregistrements <scratchpad>\g3\enreg` (aucune séance écrite dans `Pytheas\enregistrements\sessions`, dernière = 2026-11-30_082112_q41). Fenêtres Godot hors écran, une à la fois. Scripts : `scratchpad\336006df4e0be72a\...\scratchpad\g3\` (`g3run.sh`, `pilote_noeud.gd`, `lieu.sh`, `lieu2.sh`, `chaine*.sh`, `scen\`). PC chargé : aucune mesure de cadence. Captures `captures\recette_main\mf_g3_*` (61 fichiers).

## Points ajoutés (02/12)
| Point | Verdict | Preuve |
|---|---|---|
| Coffre de Port 2000 flotte | **DÉFAUT** | PDM-MORFAC-0012 (CATMOR 7, `tuiles/15/16393/11186/flottants.glb`, N 470645,9 E 604358,0 = MORFAC CATMOR 7 de XX5P2000). Pilote Godot, `y_global` du nœud (eau = Y 0) : marée 7,94 (PM) → -3,15 ; marée 0,95 (BM) → +3,84. Modèle local y -0,5..+0,78 : sous l'eau de 2,4 à 3,6 m à PM, 3,3 à 4,6 m au-dessus à BM ; il ne flotterait qu'à marée = -zh = 4,79 m. Captures `mf_g3_coffre_pm_vue3d`, `mf_g3_coffre2_bm_vue3d` (cylindre au-dessus de l'eau à BM, à gauche), `mf_g3_coffre_pm_instructeur_zoom` (symbole MORFAC à la position). |
| Feu flottant de Calshot Spit posé | passé | BSOL-LITFLT-0001 (`flottant_feu`, x 502776,74 y 617437,38 = 50,80583 N 1,29394 W, OSM node 672436720) : `y_global` 0,0 à marée 5,97 (PM) et 2,74 ; flotte sur l'eau (rouge, visible à ~250 m : `mf_g3_calshot_pm_vue3d`) ; carte instructeur : « Calshot Spit Fl.W.5s10M » à sa position, bouée cardinale Calshot au NE (`mf_g3_calshot_pm_instructeur_zoom`). |

**Cause du défaut coffre** : `poste/vue3d/decor_tuiles.gd:167` et `:306` (racine de décor à `y = -(maree + zh)`), `:793-812` (`_assembler_monde` met `flottants.glb` sous le même nœud que `terrain.glb`, sans le traiter en flottant) ; le balisage, lui, met les flottants à Y = 0 (`decor_balisage.gd:141`). La doc `30_monde.md` § 7.x annonce « aucun changement côté Phileas » : faux. Même cause pour tous les `*-PONTON-*` de `flottants.glb` (non mesurés).

## Point 5 : balisage (monde E)
| Objet | Carte instructeur | ECDIS | Radar | 3D | Verdict |
|---|---|---|---|---|---|
| Greenwich (BLSU-LITVES-0001, `bateau_feu`) | « LtV Greenwich Lightvessel », F.W et Fl.W.5s15M (`greenwich_nuit_instructeur_zoom`) | présent (`greenwich_nuit_ecdis`) | écho faible à 0,5 NM devant (`greenwich_nuit_radar`) | nuit : point blanc à l'horizon (`greenwich_nuit_vue3d`) | passé (écho radar à peine visible) |
| AP3 (BFLA-BOYLAT-0011) | AP3 à AP7 avec feux | AP3 à AP7, TM1 à TM5 (`ap3_02M_ecdis`) | non demandé | nuit : points rouge et vert (`ap3_02M_vue3d`) | passé (un instant d'éclat seulement) |
| Bouées de Trouville (BASE-BOYLAT-0076/0077) | présentes (carte et ECDIS : « Trouville SW », Semoy) | `trouville_ecdis` | | navire à 1,2 M, `trouville_vue3d` | passé |
| Mardyck (FR000003637/8/9000001) | absentes | | | `balisage.json` : aucune bouée à moins de 3 km sauf BFLA-BOYSPP-0027 (autre objet) | passé (par les données) |
| No3 Grand Canal du Havre | absente | | | `balisage.json` : aucune bouée de ce nom, seules PDM/SES plus loin | passé (par les données) |

## Point 6 : tuiles neuves (navire stoppé, PM coef. 95, tirant d'eau 6,4 m)
Positions identiques au 29/11 (Douvres 51,105 N 1,345 E ; Brighton 50,770 N 0,120 W ; Southampton 50,785 N 1,315 W ; Cowes 50,775 N 1,295 W). 3D chargée (`erreurs=0` des quatre fenêtres, côte visible à Douvres et Brighton), ECDIS et carte instructeur, radar : captures `mf_g3_<lieu>_{vue3d,ecdis,radar,instructeur,instructeur_zoom}`.

| Lieu | Sondeur publié (hsq ; av/arr) | Grille serveur + marée − 6,4 m | Verdict |
|---|---|---|---|
| Douvres | 16,57 ; 16,92 / 17,43 | 16,58 + 7,14 − 6,4 = 17,3 | passé |
| Brighton | 9,50 ; 9,76 / 9,83 | 9,03 + 6,96 − 6,4 = 9,6 | passé (carte DEPARE 10–20 m contre grille 9,0 m, inchangé depuis le 29/11 : à voir par ETDEL) |
| Southampton | 9,94 ; 10,01 / 10,35 | 10,54 + 5,95 − 6,4 = 10,1 | passé |
| Cowes | 12,36 ; 16,77 / 13,90 | 15,84 + 5,96 − 6,4 = 15,4 (14,3 à 17,2 aux transducteurs) | passé |

Les valeurs sont identiques à celles du 29/11 (monde f31e) : pas de changement de fonds sous ces quatre points entre f31e et E.

## Journaux
Godot : bilans `erreurs=0` ; aucun « triangulation failed » ni `SCRIPT ERROR` dans les journaux de la carte instructeur (6 lancements). Serveurs : aucune erreur.

## Non vérifié
Rendu réel et taille du coffre à PM (immergé : invisible) ; radar d'écho de bouée hors Greenwich ; feu d'AP3 en champ large ; pontons de `flottants.glb` (même cause probable) ; sondeur du point coffre et Calshot (lecteur lancé trop tôt, connexion refusée) ; aucune mesure de cadence (PC chargé).

## PID
Serveurs lancés par `srv.sh` (un à la fois, arrêtés par `taskkill /PID` de la ligne de commande contenant 47970) et fenêtres Godot (arrêt sur `--quitter-apres` ou script) : contrôle final, aucun processus à moi ni port 47970-47972 restant. Aucun fichier de la copie ni de `Pytheas` modifié.

## Références
Utilisés : `recette_monde_final.md`, `recette_commun.md`, `journal\recette_monde_final_g3.md` (version du 29/11), `recette_maree_vue.md`, `docs\30_monde.md` § 7.
Utiles : `morfac.md`, `morfac_controle.md`, `docs\50_postes.md`.
