<!-- ETDEL © 2026 — rapport de l'agent capteurs : tâche radar_bandes (J20, émetteurs X et S, accord, anneau) -->
# Rapport : deux émetteurs X et S, accord, anneau (agent capteurs)

Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar`, branche `chantier/radar`, rien de commité. Phileas et `radar_phileas`
non touchés.

## Fichiers
- `pytheas/serveur/capteurs/radar/antenne.py` : antenne SN36AF (bande S), `ANTENNES`, `antennes_du_navire` (remplace
  `antenne_du_navire`), `perte_desaccord`, lobes secondaires UIT-R M.1851-2 dans `diagramme_aller_retour`.
- `processus.py` : `Reglages.emetteur/afc/accord`, `appliquer_reglages(…, antennes)`, `ServeurRadar.antennes`,
  `_Exercice.antennes/emetteur/afc`, bascule et `ecart_accord` dans `calculer_lot`, σ des navires et balises selon la
  bande ; `dimensions_navire` rend le déplacement (kt) au lieu de σ.
- `video.py` : octet 6 = émetteur, octet 7 = indicateur d'accord (`Rayons.accord`) ; version 1 inchangée.
- `__init__.py` : docstring.
- Protocole (autorisé pour cette tâche) : `pytheas/commun/protocole.py` (schéma `radar`), `pytheas/serveur/reseau.py`
  (`_radar`), `pytheas/commun/PROTOCOLE_RESEAU.md` (§ 5 `radar`, § 7 vidéo).
- Images : `D:\CLAUDE_CODE\_SIMU\captures\radar\anneau_avant_6nm_x.png`, `anneau_apres_6nm_x.png`,
  `anneau_apres_6nm_s.png`, `bandes_ppi_6nm_x_calme.png`, `bandes_ppi_6nm_s_calme.png`, `bandes_ppi_12nm_x_calme.png`,
  `bandes_ppi_12nm_s_calme.png`, `bandes_ppi_6nm_x_vent20_pluie16.png`, `bandes_ppi_6nm_s_vent20_pluie16.png`.
- Hors dépôt (scratchpad `radar\`) : `tour2.py`, `tour_ancien_lobe.py`, `ecart.py`, `anneau.py`, `calage_s.py`,
  `x_contre_s.py`, `accord_bascule.py`, `client_radar.py`, `ppi2.py`, `arpa_v20.toml`, `reglages_txb.toml`.
- Non touché (hors périmètre) : `installation/NOTICE_RADAR.md` (ne parle que d'une antenne X ; à reprendre par l'agent
  principal) ; aucune fiche navire.

## Émetteurs du navire
`[[radars]]` (facultatif) : `bande` (« X »/« S »), `x`, `y`, `hauteur`, `antenne` (facultative : XN24AF en X, SN36AF
en S) ; le premier est TX A. Valeur inconnue : refus à l'installation, journalisé, pas de radar. Sans section : TX A =
X comme avant (toit de la timonerie + 5 m, E-Flexer 31,6 m) ; TX B = S, même x, 3 m plus bas (28,6 m), ESTIME
(plateforme basse du même mât) : **aucun navire comparable cité**, je n'ai trouvé aucune disposition publiée (question 1).

## Antenne S et sources
Furuno FAR-2137S + SN36AF (même fiche « Specifications » FAR-2117/2127/2137S, copie de la NOAA) : 3 050 MHz ± 30 MHz,
30 kW, ouverture 1,8° × 25°, lobes −24 dB (< 10°) / −30 dB, 26 tr/min (60 Hz ; 21 à 50 Hz ; réseau 60 Hz ESTIME),
impulsions et PRF du tableau commun de la série, gain 26 000/(θH·θV) = 27,6 dB. Pertes **calées à 21,0 dB** sur la
colonne S du tableau 2 de MSC.192(79) (X : 31,4 dB). σ : navires Skolnik (f^½, −2,4 dB en S), balises 0,5 m² en S
(note 3). Fouillis NRL, P.838-3 et Marshall-Palmer : mêmes fonctions, à 3 050 MHz.

## Loi de l'accord
Désaccord Δf = (accord − 0,5) × 2 × 30 MHz en MAN (plage = tolérance Furuno, ESTIME), magnétron à sa fréquence
nominale, dérive nulle (aucune source chiffrée). Puissance des échos et du fouillis × exp(−4 ln2 (Δf/B)²), B = bande
passante de l'impulsion (40/10/3 MHz) : filtre gaussien, ESTIME ; bruit inchangé. AFC : Δf de départ (commande
manuelle à l'enclenchement ou à la bascule ; 0 au début) ramené à 0 linéairement en 2,5 s (ESTIME, un tour).
Octet 7 = round(255 × perte).

## Anneau : cause et correction
**Cause** : ce ne sont pas des franges du trajet réfléchi (le fouillis de mer a F = 1 et la vidéo par mer calme n'a
aucun anneau). C'est le **plancher des lobes secondaires** de la fiche (−32 dB aller sur tout le tour) appliqué aux
navires : le porte-conteneurs « rattrapant » d'`arpa_a` (σ Skolnik ≈ 5·10⁶ m²) à 1,5 NM sort à ≈ 72 dB, −64 dB aller
et retour laissent un anneau complet à +8 dB (médiane) sur 360° (les autres anneaux plus faibles : ferries à 2,8–3 NM).
Les traînées de Phileas l'épaississent.
**Correction** : masque moyen de l'UIT-R M.1851-2, tableau 6, distribution COS² sans piédestal (la moins effilée du
tableau 4 qui tient le −28 dB / −24 dB de la fiche) : −26,882·ln(1,962·θ/θ3) − 4,6 dB, plancher −60 dB, plafonné par
les maxima de la fiche. X, aller : −30 dB à 1,5°, −43 dB à 2°, −60 dB dès 5°. Les arcs de lobes ne dépassent plus
±1,5° autour d'un très gros écho proche.

## Contrôles
- **X, TX A, accord parfait, calme** : avec l'ancien plancher remis par substitution (`tour_ancien_lobe.py`), vidéo
  **identique au bit près** à celle d'avant la tâche (arpa_a 3/6/12 NM, essai_fouillis 3/6/12 NM, arpa_a vent 20 kn) :
  tout le reste (deux émetteurs, accord, σ par bande) ne change rien. Avec la nouvelle loi, seules changent les cases
  touchées par les lobes : arpa_a 6 NM 12,7 % des cases (l'anneau), essai_fouillis 6 NM 3,3 % (anneau du ferry à 1,5 NM,
  lobes des balises, deux rayons de bord de l'étalement de la terre à ±1,6°) : niveau plus bas dans 66 à 75 % de ces
  cases (en moyenne de +2 à −2 dB), le reste est le chatoiement du bruit sur un signal devenu négligeable. Octet 7 :
  255 au lieu de 0.
- **Anneau, profil (médiane, dB au-dessus du bruit), arpa_a 6 NM** : calme, avant 8,4 / 7,7 dB à 1,50 / 1,625 NM,
  après −1,55 / −1,57 (bruit seul −1,6) ; 0,5–1,375 et 1,75–2 NM inchangés (−1,6). Vent 20 kn : avant 9,2 / 8,3 dB
  à 1,5 / 1,625 NM (fouillis voisin 1,2 et 0,3), après 0,8 / 0,5 dB, sur la pente du fouillis.
- **Bande S, MSC.192(79) tableau 2** (15 m, 1,2 µs, seuil 4,45 dB) : petit navire avec réflecteur 3,40 NM (3,7 ;
  −8,2 %), bouée avec réflecteur 3,47 (3,6 ; −3,6 %), bouée 3,21 (3,0 ; +7,0 %), navire de 10 m 2,81 (3,0 ; −6,2 %),
  SOLAS > 5 000 GT 10,2–10,7 (11 ; −7 à −3 %), > 500 GT 7,26 (8 ; −9,2 %), côtes 60/6/3 m 19,4/7,4/5,4 (−2,8/−8,0/
  −10,0 %) ; marque de chenal (note 3) 1,48 NM pour 1,0 (+48 %, question 3). X inchangé (rapport radar_provisoire).
- **Fouillis et pluie, S contre X** : σ⁰ du NRL −9,3 dB à 1 NM, −11,1 à 2 NM, −12,6 à 4 NM (états 2 à 6) ; η de pluie
  −19,6 dB ((λX/λS)⁴) ; atténuation 16 mm/h sur 10 NM aller-retour 0,16 dB contre 12,3 (P.838-3). Ce sont les écarts
  des sources. Mais **dans la chaîne**, rapporté au bruit, le fouillis de mer est +7 dB **plus fort** en S (C/N 20 kn,
  1 NM : 19,2 contre 12,1 dB) et l'écho de pluie à peu près égal (16 mm/h, 1 NM : 17,7 contre 19,0 dB), parce que le
  calage OMI demande une chaîne S plus sensible de 13 dB (pertes 21 contre 31,4 dB) pour sortir des cibles de σ 10 fois
  plus faibles. Rapport signal/fouillis (20 kn) : navire de 10 kt +2,4 dB à 1 NM et +5,3 dB à 2 NM en S ; bouée selon
  les lobes du trajet réfléchi (S : −3,4 dB à 1 NM, dans un creux ; +19,5 à 2 NM ; X : 16,9 / 9,5). Question 2.
- **Bascule** (lancement réel, `arpa_a`, message `radar` en TCP) : TX A → TX B → TX A : premier rayon du nouvel émetteur
  à l'instantané qui suit la réception (0,1 s simulée), un seul émetteur dans la vidéo à tout instant (octet 6), TX B à
  26 tr/min (887 rayons/s). Coût d'un tour (même processus) : TX A 0,299 s, TX B 0,300 s, TX A 0,290 s.
- **Accord** : perte (dB / octet 7) en MAN, impulsion 0,7 ou 1,2 µs (B 3 MHz) : 0,51 −0,5 / 228 ; 0,52 −1,9 / 164 ;
  0,53 −4,3 / 94 ; 0,55 −12 / 16 ; 0,60 −48 / 0 ; 0,3 µs (10 MHz) : 0,55 −1,1 / 199 ; 0,60 −4,3 / 94 ; 0,70 −17 / 5 ;
  0,07 µs (40 MHz) : 0,70 −1,1 / 199 ; 1,0 −6,8 / 54. Lancement réel : MAN 0,52 → octet 7 = 164 ; AFC enclenché à
  16,5 s → 186, 213, 234, 249, 255 à 19,0 s (2,5 s).
- **Déterminisme** : deux lancements réels, TX B (fichier de réglages), vent 20 kn et pluie forte : 18 461 rayons
  communs, **18 461 identiques au bit près**. Hors serveur : TX A identique à l'avant (ci-dessus).
- **Protocole** : admis `emetteur` 0/1, `afc`, `accord` 0 et 1 ; refusés (lecture) : message sans aucun des six
  champs, emetteur −1, 0,5, « A », true ; afc 1 ; accord 1,2, −0,1, « x » ; refusé (serveur) : emetteur 2 (« de 0 à 1
  (TX A (X), TX B (S)) »). Lancement réel : accusés et erreurs comme attendu.

## Protocole (pour l'agent interface)
Message `radar` : trois champs facultatifs de plus, `emetteur` (entier, 0 TX A, 1 TX B), `afc` (booléen, vrai au
départ), `accord` (0 à 1, 0,5 accordé) ; au moins un des six. Vidéo, version 1 : octet 6 = émetteur calculé, octet 7 =
indicateur d'accord 0–255 (barre TUNE : 255 = accordé) ; la barre ne s'affiche qu'en émission (UG 3.16). TX B en
bande S tourne à 26 tr/min (les rayons arrivent plus vite) ; le libellé « TX B (S) » peut se tirer de l'octet 6. La
fenêtre doit renvoyer `emetteur` quand l'opérateur bascule ; échelle et impulsion sont gardées.

## Questions (avec leur défaut)
1. **Position de l'antenne S** sans `[[radars]]` : défaut ESTIME, même x que l'antenne X, 3 m plus bas ; à remplacer
   par la disposition réelle (ETDEL ou fiche).
2. **Sensibilité de la chaîne S** : calée sur le tableau 2 (pertes 21 dB), elle montre plus de fouillis de mer au-dessus
   du bruit qu'en X (+7 dB), alors que les réflectivités des sources sont 9 à 20 dB plus faibles. Défaut : calage OMI
   tel quel, le gain de l'écran rattrape ; autre choix : mêmes pertes qu'en X (31,4 dB), cibles S 25 à 30 % en deçà
   du tableau. À juger par ETDEL à l'écran.
3. **Marque de chenal en S** (note 3 : 0,1 m², 1 m, 1 NM) : simulée à 1,48 NM. Défaut : calage sur les quatre cibles du
   corps du tableau, note 3 hors calage.
4. **Lobes secondaires** (question 15 du § 6.3) : défaut désormais masque **moyen** COS² de M.1851-2 plafonné par la
   fiche ; masque de crête (+4,6 dB) si ETDEL veut des arcs plus marqués.
5. **Loi de l'accord** (filtre gaussien, plage ±30 MHz, AFC 2,5 s), ESTIME : défaut ces valeurs ; dérive à la chauffe
   nulle faute de source.
6. **Délai de bascule** : défaut 0,1 s (lot suivant) ; MSC.192(79) § 5.8 admet jusqu'à 5 s de veille à émission.
7. **Rotation de la SN36AF** : défaut 26 tr/min (réseau 60 Hz) ; 21 tr/min sur un navire en 50 Hz.
8. **Réflexion sur une mer agitée** (Ament : coefficient de réflexion cohérente réduit par la houle) : non faite, hors
   de la cause de l'anneau ; défaut : mer lisse pour la propagation des cibles.

## Références
### Documents utilisés
- Tâche `.claude/taches/radar_bandes.md` ; rapports `.claude/taches/journal/radar_provisoire.md`, `radar_fouillis.md`.
- `docs/20_instruments.md` § 6.3, 0.39.0, questions 11, 15, 16, 29 ; `docs/recherches/radar_bridgemaster_e.md`.
- Sperry Marine, *BridgeMaster E Radar User Guide* 65800010A, UG 1.4, 3.3–3.4, 3.16, annexe A.
- Furuno, *FAR-2117/2127/2137S Specifications* (antennes XN24AF, SN36AF ; copie NOAA PSL, lue le 15/11/2026).
- OMI MSC.192(79), tableau 2 et notes 1 à 4, § 5.1.2, 5.8.
- UIT-R M.1851-2 (12/2023), tableaux 4 et 6 ; UIT-R P.838-3 (03/2005).
- Gregers-Hansen et Mital (2012), NRL/MR/5310--12-9346 ; Skolnik (1974), IEEE Trans. AES-10 (2) ; Skolnik (2001),
  *Introduction to Radar Systems* ; Marshall et Palmer (1948).
- Code : `pytheas/commun/protocole.py`, `PROTOCOLE_RESEAU.md`, `pytheas/serveur/reseau.py` ; lecture seule de
  `chantiers/radar_phileas/poste/radar/traitement_radar.gdshaderinc` et `trainees.gdshader` (pour écarter le client).
### Documents utiles
- CEI 62388 ; Ament W. S. (1953), *Toward a theory of reflection by a rough surface*, Proc. IRE 41 ; Nathanson,
  *Radar Design Principles* ; notice d'installation BridgeMaster E (accord grossier, interswitch).
