<!-- ETDEL © 2026 — compte rendu : onglets d'une fenêtre Instruments calée au poste instructeur, tri des instruments en double (séance d'essai du 14/12/2026) -->
# Onglets des fenêtres calées et tri des instruments en double

Chantier `onglets` (branche `chantier/onglets`, depuis `main` 88677af). Ni push, ni fusion, ni reconstruction de `_SIMU_ESSAI`.

## A. Les onglets ne suivent pas
Mots d'ETDEL (16/12/2026) : « si on les fixe dans l'instructeur, les onglets ne suivent pas… Le seul moyen d'avoir tous les onglets, c'est de lancer une fenêtre non calée dans la création de cabine, à connecter, et choisir les onglets. »

### Diagnostic (écrit avant la correction)
**Ni la compilation, ni la barre d'onglets.** Même serveur du dépôt, même suite de gestes, poste du dépôt puis `_SIMU_ESSAI\Phileas\Phileas-Instruments.exe` : mêmes lignes, mêmes captures. L'exécutable embarque bien les appareils et les instruments (capture en mosaïque, `--role fe700,gp170,gps,loch,fa170,rd33,ds80,rd50,navipilot,indicateurs,mosaique`).

| Fenêtre Instruments | Avant | Après |
|---|---|---|
| calée, jamais passée en « Simulation », exercice lancé | **grand numéro, aucun onglet** ; « Simulation » alors refusé | ses onglets, tous, dès le lancement |
| calée, passée en « Simulation » en préparation | ses onglets ; suit chaque changement de l'instructeur | inchangé |
| libre (accueil) | choix libre des onglets | inchangé |

Quatre défauts sur le chemin « caler une fenêtre », chacun reproduit par un test avant correction (lignes de 88677af) :

1. **Cause principale.** Un écran placé reste en mode « configuration » (grand numéro) tant que l'instructeur ne clique pas « Simulation » (`Pytheas/pytheas/serveur/cabines.py:254` et `:284`, `Phileas/poste/poste.gd:723`). L'exercice lancé, ce clic est refusé (`Pytheas/pytheas/serveur/reseau.py:263` et `:1608`) : la fenêtre garde son numéro jusqu'à l'arrêt.
   Trace du 14/12 : aucune bascule dans les journaux du poste instructeur de la séance ; Phileas Instruments ouvert sept fois sur ce PC entre 17:12 et 17:18 (six fois l'écran 6, calé ; une fois l'écran 1) et refermé en 7 à 96 s ; le téléphone calé relancé de même. Puis une fenêtre libre à 18:00:31, avec tous les onglets cochés.
2. **Deux fenêtres d'un même moniteur ne se calent pas ensemble** (`cabines.py:341`) : « écran 2 de DESKTOP-AIDAN7D déjà couvert par « vue centre » », refusé trois fois à ETDEL (messages 67 à 69). La règle visait les fenêtres étendues à plusieurs écrans.
3. **Instruments relancé avant la vue prend la place de la vue** (`cabines.py:248`) : vu le 14/12 à 17:16:28, fenêtre refermée 7 s plus tard.
4. **Téléphone lancé dans l'autre sens : autre écran, sans place** (`cabines.py:81`) : le téléphone d'ETDEL était l'écran 3 debout (1116 × 2484) et l'écran 7 couché (2484 × 1116).

Piste écartée : des cases cochées vite et perdues par le retour du serveur. Le retour prend 4 à 7 ms, 11 ms au plus, zone `manche` comprise.

### Correction (côté serveur seulement)
- `reseau.py`, deux endroits : après `salle.lancer` (action « lancer »), tous les écrans placés passent en simulation ; dans `_ecran`, juste après `cabines.annoncer`, un écran placé qui s'annonce pendant l'exercice aussi. La disposition reste figée pendant l'exercice (§ 11.11, question 1, inchangée).
- `cabines.py` : `annoncer` (téléphone tourné ; place de la même application d'abord), `normaliser` (deux fenêtres d'un même écran admises, sauf avec des écrans joints), `application_des_roles` (radar et ECDIS reconnus).
- Consignes : `docs/50_postes.md` § 10 et § 11.11 ; `PROTOCOLE_RESEAU.md` § 3 et § 5.

### Deux lectures de « les onglets ne suivent pas »
- **Fausse à la reproduction, corrigée** : la fenêtre calée ne montre aucun onglet.
- **Conforme aux consignes, laissée en question ouverte** (`docs/50_postes.md`, question 23) : un écran Instruments placé reçoit « Conning complet », donc huit onglets et aucun appareil, cases grisées ; « Onglets au choix » repart de zéro. Recommandation : cocher d'avance les onglets du conning quand on y passe.

### Android
Même projet, même code de poste et même filtre d'export que l'exécutable Instruments (`Pytheas/installation/export_presets.modele.cfg:170` et `:216`) : l'application avait les mêmes défauts 1 et 4. Le remède étant au serveur, l'APK n'est pas à refaire pour A. Non essayé sur un appareil.

### Vérifications de A
- `tests/serveur/test_ecrans_cales.py` : 4 tests, tous en échec avant, tous passés après.
- `tests/serveur` : 197 passés, 1 échec, 0 sauté. L'échec, `test_trafic_statut.py::test_session_statut_change_a_un_point_de_route_rejouee` (« BB » pour « BLB »), est instable et sans lien : rejoué seul 4 fois avec la correction (1 échec) et 4 fois sans (2 échecs) ; déjà noté dans `fusion_navires.md`.
- Vrai serveur et vraies fenêtres, dépôt et exécutable : onglets montrés au lancement.
- Captures : `captures\onglets_instruments\a1_…` (avant), `a2_…` (après).
