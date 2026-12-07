<!-- ETDEL © 2026 — note de construction de la 0.16.0 (J9a) : pilote automatique, loi revue, cap au dixième, source du cap -->
# 0.16.0 (J9a) — Pilote automatique : loi revue, cap au dixième, source du cap

Retour d'ETDEL sur la 0.15.x (essai du 29/10/2026, E-Flexer, session `2026-10-29_193049_preparation`) : pilote engagé
vers le 069 pendant une abattée, cap à suivre 095 ; le navire vient au cap avec un dépassement d'environ 8° (jusqu'au
103), puis revient très lentement et reste plusieurs minutes à 2° sous la consigne, barre à zéro. Demandes : revoir la
loi (anti-emballement de l'intégrale, intégrale suspendue pendant les grands écarts et les virages, réglage fonction de
la vitesse borné), sans retoucher aucun coefficient hydrodynamique ; cap à suivre au dixième de degré ; choix de la
source du cap (gyrocompas ou compas magnétique).

Code : `pytheas/serveur/pilote.py` ; banc : `tests/validation/banc_pilote.py` ; essais : `tests/validation/
test_pilote.py` (banc de la 0.15.1, mis à jour) et `tests/validation/test_pilote_0160.py` (critères de la 0.16.0).

## 1. Diagnostic de la session d'ETDEL

La session (Pytheas 0.15.1) se rejoue au bit près avec le code courant (`python -m pytheas.outils.rejouer`, 1 485
lignes de trace, écart nul). Faits relevés (rejeu instrumenté, état interne du pilote) :

- **Pas de vent ni de courant** dans cette session (préparation à 0 nœud, aucun réglage d'environnement au journal) :
  le défaut ne vient pas du vent.
- Pilote engagé au pas 20938 (t = 418,8 s) au cap vrai 067,7° **pendant une abattée de 57°/min sur tribord, à
  5,8 nœuds** (barre à main à 45° sur tribord, pas variables En avant toute en train de croître) ; cap 095 donné 3,5 s
  plus tard ; limite de barre portée de 20° à 40°, puis gain de 1,5 à 2.
- **Dépassement** : la loi 1 relançait la consigne depuis l'ancien cap de référence (067,7°) **à taux nul**, alors que
  le navire était déjà au 072 et tournait à 57°/min. La consigne a traîné jusqu'à 10° derrière le navire ; le terme
  dérivé (r − r_r) poussait le navire à suivre le taux de la consigne (barre +7° à 10° de la consigne, navire en
  avance) : il est arrivé au 095 à 24°/min alors que la consigne n'était qu'au 085 → cap 103,09° au pas 26000.
- **Retour lent** : contre-barre 4,5·T avec T = L/u (20 s à 20 nœuds) : T_d = 90 s, pôle lent ≈ 5·T ; l'intégrale
  (T_i = 6·T) s'est emballée pendant le dépassement (−5,8° de barre) et a tenu le navire à 2° sous la consigne, barre
  ≈ 0, pendant plusieurs minutes. À l'engagement, T = 202,5/2,97 = 68 s (T_i = 410 s, T_d = 306 s).

## 2. Loi 2 (0.16.0)

Notations : ψ cap mesuré (source en vigueur), r vitesse de giration, u vitesse longitudinale, L longueur (Lpp),
w = taux limite (`taux_max`), dt = 20 ms.

| | Loi 1 (0.15.1) | Loi 2 (0.16.0) |
|---|---|---|
| Temps caractéristique | T = L / max(\|u\|, 2 m/s) | T = L / max(\|u\|, 0,1·√(g·L)) : borné à √(L/g)/0,1 (E-Flexer 45 s, ferry de 100 m 32 s, KVLCC2 57 s) |
| Départ de la consigne (engagement, nouveau cap) | ancien cap de référence, taux nul | cap **mesuré**, taux **mesuré** borné à ±w |
| Accélération de la consigne | a = w/T | a = w/(2·T) |
| Navire en avance sur la consigne | consigne inchangée (le pilote le retient) | consigne rattrapée : ψ_r = ψ, r_r ramené sous √(2·a·\|reste\|) |
| Fin du virage | dès que ψ_r atteint le cap à suivre | ψ_r au cap à suivre à moins de 4·a·dt de taux ; sinon la consigne dépasse et revient |
| Barre | δ = −K_p·(e + T_d·ė) + I, e = ψ − ψ_r, ė = r − r_r | idem |
| Intégrale | İ = −(K_p/T_i)·e, T_i = 6·T, hors virage et hors butée | İ = −(K_p/T_i)·sat(e, ±1°), T_i = 4·T, hors virage, hors butée et tant que l'écart se résorbe en moins de 3·T (−e·ė·3·T ≥ e²) |
| Borne de l'intégrale | ±limite/2 | ±limite/2 |
| Réglages par défaut | gain 1,5 ; contre-barre 4,5 | gain 3,0 ; contre-barre 3,0 |

Inchangés : changement de cap au plus court (à 180° pile, par tribord), limite de barre 20° par défaut, taux limite
30°/min jusqu'à 200 m (30·200/L au-delà), alarme d'écart de cap (au cap de référence, hystérésis 80 %), bornes des
réglages, reprise en manuel par un ordre de barre.

Pourquoi chaque élément :
- **Consigne recalée** sur le cap et le taux mesurés : la cause du dépassement de la session.
- **Rattrapage** : un navire qui précède la consigne vers le cap à suivre n'est plus « retenu » (le terme dérivé
  l'obligeait à garder le taux de la consigne tout en étant en avance) ; le taux de la consigne est ramené sous la
  courbe de freinage pour arriver sans dépasser.
- **T borné** à basse vitesse : à 6 nœuds, T_i et T_d n'explosent plus (68 s → 45 s pour l'E-Flexer).
- **Intégrale** : saturée (un dépassement de quelques degrés ne l'emballe plus), suspendue pendant les virages et
  tant que le navire revient de lui-même ; un écart qui ne se résorbe pas (vent établi) reste intégré : pas de
  blocage sous vent fort (un seuil fixe de « grand écart » au-delà duquel on n'intègre plus bloque l'intégrale quand
  le vent demande plus de barre que K_p × seuil ; essayé, écarté).
- **Gain 3, contre-barre 3, a = w/(2·T)** : nécessaires au KVLCC2 (instable de route, lent à arrêter son abattée) ; à
  1,5/1,5 il dépasse de 2,6 à 5,9° ; les ferries s'en accommodent (dépassements ≤ 0,7°).
- **Essayé et écarté** : anticipation de barre proportionnelle au taux de la consigne (δ_ff = G·T·r_r, Nomoto avec
  K' ≈ 1) : dépassements accrus (2,5° pour l'E-Flexer, 12° pour le KVLCC2 à G = 1) ; contre-barre seule à 3 ou 4,5 :
  dépassement de la session 3,1 à 3,4° tant que la consigne n'est pas rattrapée.

## 3. Constantes nouvelles (ESTIME, méthode : banc ci-dessous)

| Constante | Valeur | Méthode |
|---|---|---|
| `FROUDE_ADAPTATION_MIN` | 0,1 | banc, session d'ETDEL (pilote engagé à 5,8 nœuds) ; Fn de service : KVLCC2 0,14, E-Flexer 0,26 : pas de borne en route ; borne à 8,7 nœuds pour l'E-Flexer, 10,9 nœuds pour le KVLCC2 (celui du banc, à 10 à 12 nœuds, en est proche) |
| `FACTEUR_ACCELERATION` | 2 | banc : à 1, le KVLCC2 dépasse de 2,9° sur bâbord |
| `FACTEUR_INTEGRALE` | 4 | banc : à 6, 2 à 3 min d'écart après un virage sous vent fort (trim à refaire au nouveau cap) |
| `ECART_INTEGRALE` | 1° | banc : saturation de l'écart intégré |
| `FACTEUR_RESORPTION` | 3 | banc : à 1, intégrale emballée pendant le lent retour du KVLCC2 ; à 10, ferries 2 à 3 min hors ±0,5° sous vent fort |
| `ARRIVEE_TAUX` | 4 | profil de la consigne : il atteint le cap à ≈ 2·a·dt |
| `GAIN_DEFAUT` | 3,0 (loi 1 : 1,5) | banc, KVLCC2 |
| `CONTRE_BARRE_DEFAUT` | 3,0 (loi 1 : 4,5) | banc, KVLCC2 (1,5 : dépassements 2,6 à 5,9° ; 4,5 : retours lents) |

Aucun coefficient hydrodynamique n'est touché.

## 4. Résultats du banc

Conditions : zone d'essai, eau profonde, réglages par défaut. Changements de cap depuis le 000 après la prise d'erre
(KVLCC2 : 900 s En avant toute, ≈ 12 nœuds ; ferries : 60 s à leur vitesse de service), le navire posé au départ en
eau profonde selon le sens du changement (fond de 100 m : h/T ≥ 4,8 pour le KVLCC2, aucune correction de petits fonds).
Vent fort : 30 nœuds (force 7, grand frais), établi dès le départ, par le travers tribord du cap à suivre. Tenue :
600 s au 000, vent de 30 nœuds du 090. « ±0,5° » : temps après la fin du virage de la consigne pour tenir le cap à
±0,5° sans en ressortir (0 : déjà tenu) ; « résiduel » : écart maximal sur la dernière minute.

**Correction du banc de la 0.15.1** : la route de ses changements de cap vers l'Est menait le KVLCC2 sur le Seuil de
la Passe (cote 18 m) : petits fonds (h/T < 4) puis échouage (navire figé) ; les résultats du KVLCC2 sur tribord de la
note j7b en étaient faussés. Le banc pose désormais le navire en eau profonde et vérifie h/T ≥ 4 et l'absence de
figeage.

### 4.1 Session d'ETDEL rejouée au banc
E-Flexer repris dans l'état exact de la session au pas de l'engagement (rejeu au bit près), mêmes réglages du pilote
aux mêmes pas (engagement, 095, limite 20 → 40°, gain 1,5 → 2), jusqu'au pas 41555 (ETDEL change ensuite le cap à
suivre). Avec la loi 1, le banc retrouve la session **au bit près** (cap vrai 103,08739884471355° au pas 26000).

| Loi | Dépassement | Entrée dans ±1° (après l'ordre) | Fin du virage (après l'ordre) | ±0,5° après la fin du virage | Résiduel |
|---|---|---|---|---|---|
| 1 (0.15.1) | **8,10°** | jamais en 412 s | 98 s | jamais | **1,97°** (093,0 pour 095) |
| 2 (0.16.0) | **0,01°** | 63 s | 75 s | **0 s** | **0,01°** |

### 4.2 Changements de cap et tenue (sans vent ; vent fort de 30 nœuds)

| Navire | Essai | Loi 1 : dépassement / ±0,5° / résiduel | Loi 2 : dépassement / ±0,5° / résiduel |
|---|---|---|---|
| E-Flexer | +30°, sans vent | 0,38° / 61 s / 0,21° | 0,01° / 7 s / 0,01° |
| E-Flexer | +90° (−90°), sans vent | 0,66° / 308 s / 0,09° | 0,01° / 29 s / 0,01° |
| E-Flexer | +30°, vent fort | 0,76° / 258 s / 0,17° | 0,30° / 0 s / 0,01° |
| E-Flexer | +90°, vent fort | 1,04° / 316 s / 0,13° | 0,36° / 4 s / 0,00° |
| E-Flexer | −90°, vent fort | 0,50° / 295 s / 0,06° | 0,03° / 65 s / 0,00° |
| E-Flexer | tenue, vent fort de travers | écart max 0,09° | écart max 0,01° |
| Ferry de 100 m | +30°, sans vent | 0,42° / 45 s / 0,06° | 0,01° / 7 s / 0,00° |
| Ferry de 100 m | +90° (−90°), sans vent | 0,63° / 210 s / 0,01° | 0,02° / 15 s / 0,00° |
| Ferry de 100 m | +30°, vent fort | 1,17° / 185 s / 0,16° | 0,48° / 0 s / 0,00° |
| Ferry de 100 m | +90°, vent fort | 1,44° / 207 s / 0,03° | 0,71° / 89 s / 0,00° |
| Ferry de 100 m | −90°, vent fort | 0,63° / 269 s / 0,03° | 0,04° / 76 s / 0,00° |
| Ferry de 100 m | tenue, vent fort de travers | écart max 0,19° | écart max 0,00° |
| KVLCC2 | +30°, sans vent | 0,35° / 93 s / 0,35° | 0,57° / 127 s / 0,13° |
| KVLCC2 | +90°, sans vent | 0,40° / 136 s / 0,26° | 0,52° / 140 s / 0,14° |
| KVLCC2 | −90°, sans vent | 1,60° / jamais / 0,69° | 1,43° / 244 s / 0,28° |
| KVLCC2 | +30°, vent fort | 0,27° / 86 s / 0,24° | 0,44° / 0 s / 0,09° |
| KVLCC2 | +90°, vent fort | 1,00° / 676 s / 0,41° | 0,86° / 256 s / 0,10° |
| KVLCC2 | −90°, vent fort | 0,00° / 613 s / 0,43° | 0,85° / 551 s / 0,35° |
| KVLCC2 | tenue, vent fort de travers | écart max 0,20° | écart max 0,05° |

Taux de giration au milieu du virage : inchangé (taux limite par défaut) ; barre maximale : ferries 8 à 9° (loi 1 :
10 à 12°), KVLCC2 18 à 20°. Durée d'un essai de changement de cap : 300 s + 6 s par degré (KVLCC2 : 9 s par degré).

Vent de 40 nœuds (force 8, information, hors critères) : ferries, dépassement ≤ 1,25°, ±0,5° en 95 à 132 s ; KVLCC2,
dépassement ≤ 1,24°, ±0,5° en 0 à 570 s ; tenue au 000 par vent de travers : écart max ≤ 0,09°.

### 4.3 Critères (ETDEL, 0.16.0)
- Dépassement < 2° : **tenu partout** (session d'ETDEL, trois navires, avec et sans vent fort).
- Cap tenu à ±0,5° moins de 2 min après le virage : **tenu** pour la session d'ETDEL, l'E-Flexer et le ferry de 100 m,
  avec et sans vent fort ; **non tenu par le KVLCC2** après un changement de cap de 90° (140 à 551 s) et de 30° sans
  vent (127 s) : écart consigné (§ 5).
- Écart résiduel < 0,5° en fin d'essai : tenu partout.

## 5. Écart consigné : le KVLCC2 lent à tenir ±0,5°
Le KVLCC2 (instable de route, mono-hélice, ≈ 11 nœuds après son virage) arrête son abattée à 20° de barre (limite par
défaut) avec un dépassement de 0,5 à 1,4°, puis revient au cap très lentement : 5 à 7° de barre ne lui donnent que 0,3
à 0,6°/min de giration pendant plusieurs minutes (vitesse qui remonte, dérive qui s'éteint). Aucun réglage essayé
(gain 1,5 à 3, contre-barre 1,5 à 4,5, intégrale de 4 à 6·T, suspension de 1 à 10·T, accélération de la consigne
w/T à w/(2·T)) ne le ramène dans ±0,5° en moins de 2 min après un changement de 90°. Pas de retouche des coefficients
(règle 1). Essais `test_cap_tenu_a_un_demi_degre_en_moins_de_2_min` du KVLCC2 en xfail strict. Pistes : limite de
barre plus grande (35°) pour ce navire, taux limite plus bas, ou une loi propre aux grands navires (question à
ETDEL).

## 6. Cap à suivre au dixième de degré
Vérifié et essayé (`test_cap_au_dixieme_retenu_publie_journalise`) : `borner_reglage` ne fait que ramener le cap dans
[0, 2π[ (aucun arrondi), `regler` le retient tel quel, la fin du virage pose la consigne exactement au cap à suivre,
`etat_public` le publie en flottant, le monde le journalise tel quel (JSON au format repr : aller-retour exact).
Seule la ligne du journal texte du serveur (`serveur.log`) l'écrit à 4 décimales (en radians), pour lecture.

## 7. Source du cap (gyro ou magnétique)
- `pilote.SOURCES_CAP = ("gyro", "magnetique")` (à recopier dans le protocole), défaut « gyro » ; champ public
  `source` (dans `CHAMPS_PUBLICS`, publié par `etat_public`) ; réglage `source` accepté par `borner_reglage`
  (ErreurProtocole pour une source inconnue) ; un état sans `source` (0.15.x) se lit « gyro » (`pilote.source()`).
- Les mesures passées au pilote (`Mesures.cap`) sont toujours celles de la source en vigueur : cap vrai du gyrocompas,
  ou cap compas du magnétique (cap vrai − déclinaison − déviation) ; le cap à suivre est alors un cap compas.
- Changement de source (`regler`, avec les mesures de la NOUVELLE source) : cap à suivre et cap de référence = cap
  mesuré par la nouvelle source, taux de référence nul, intégrale remise à zéro, pas de virage (un virage en cours est
  annulé) ; un cap donné dans le même réglage s'applique ensuite (changement de cap depuis le cap repris) ; même source
  : rien n'est repris. Remarque : la remise à zéro de l'intégrale (demandée) fait perdre le « trim » du vent : sous vent
  fort, le navire s'écarte un peu le temps que l'intégrale se refasse (≈ T_i) ; la garder rendrait la reprise
  entièrement sans à-coup (à trancher).

### Ce que doit faire le monde (agent principal)
1. `Monde.mesures_pilote(navire, etat=None, source=None)` : cap de la source demandée (par défaut celle de l'état du
   pilote, `pilote.source(etat_pilote)`) : « gyro » → cap vrai (comme aujourd'hui) ; « magnetique » → cap compas
   (même calcul que `capteurs.mesurer`, clé `magnetique.cap`). r et u inchangés.
2. Au début du pas, pour chaque réglage déposé : `source_apres = reglage.get("source", pilote.source(actuel))`, puis
   `regler(actuel, reglage, self.mesures_pilote(navire, source=source_apres))`. Même chose pour l'état prévu de
   l'accusé (`reseau._pilote`).
3. `_piloter` : mesures de la source de l'état du pilote.
4. Protocole : `source` dans `CHAMPS_PILOTE` (chaîne ou null) et dans `_PILOTE` (chaîne, défaut « gyro ») ;
   `SOURCES_CAP` ; Godot (`Protocole.EtatPilote.source`, `Protocole.SOURCES_CAP`).
5. Instrument de la source hors service : le pilote n'a plus de mesure ; comportement à décider (reprise en manuel avec
   alarme, comme un vrai pilote qui perd son compas).

## 8. Rejeu
- **Session jouée avec la loi 2** : rejouée au bit près (la loi est une fonction pure de l'état du pilote dans
  `EtatNavire.discrets["pilote"]`, qui contient tout ce qui évolue : consigne, intégrale, loi, source) ; essais
  `test_monde_deterministe_et_restaure_au_bit_pres_avec_la_loi_2` et, côté noyau,
  `test_rejeu_au_bit_pres_avec_pilote_marques_et_meteo` (passe).
- **Session antérieure (0.15.x) rejouée avec la loi 2 : elle diverge forcément dès que le pilote est engagé.**
  Option prévue : l'état porte sa loi (champ interne `loi` ; absent : loi 1). `pilote_initial(parametres,
  pilote.LOI_0151)` donne l'état initial de la 0.15.x, aux mêmes champs (ni `loi` ni `source`), aux réglages par défaut
  de la 0.15.x (gain 1,5, contre-barre 4,5) ; `regler`, `pas_pilote` et `reprendre_manuel` gardent alors la loi 1 au
  bit près (code de la 0.15.1 conservé : `_regler_0151`, `_pas_0151`). À faire par l'agent principal : un attribut
  `Monde.loi_pilote` (défaut `pilote.LOI_PILOTE`) utilisé par `Monde.pilote()` (`pilote_initial(parametres,
  self.loi_pilote)`), posé à `pilote.LOI_0151` par `pytheas.outils.rejouer` pour une session antérieure à la 0.16.0
  (`version_avant(version, (0, 16, 0))`, comme `VERSION_SERVICE_PROPULSEURS`). Vérifié au banc : la session d'ETDEL
  rejouée avec la loi 1 retrouve le cap enregistré au bit près (`test_session_etdel_loi_0151_au_bit_pres`).

## 9. Essais
- `tests/validation/test_pilote_0160.py` : 18 essais rapides (cap au dixième ; source : bornage, publication, état
  ancien, reprise sans à-coup ; loi 2 : T borné, consigne recalée, rattrapage, intégrale protégée, fin de virage
  toujours atteinte (7 cas), fonctions pures, monde déterministe et restauré au bit près ; loi 1 : état et suite
  inchangés, session d'ETDEL au bit près) et 37 essais lents (`lent`) : session d'ETDEL avant/après ; dépassement et
  résiduel (18 cas) ; cap tenu à ±0,5° en moins de 2 min (18 cas, dont 5 du KVLCC2 en xfail strict).
- `tests/validation/test_pilote.py` : banc de la 0.15.1 aux défauts de la 0.16.0 (critères inchangés), eau profonde
  et navire jamais figé vérifiés.
- Banc : `tests/validation/banc_pilote.py` (`loi=` pour comparer, `essai_session_etdel`, `changement` mémorisé).

## Références

### Documents utilisés
- Session d'ETDEL du 29/10/2026 (`2026-10-29_193049_preparation`, Pytheas 0.15.1 : journal_ordres.jsonl,
  trace_etats.csv, preparation.toml, serveur.log), rejouée avec `pytheas.outils.rejouer`.
- Nomoto K., Taguchi T., Honda K., Hirano S. (1957). *On the steering qualities of ships*. International Shipbuilding
  Progress 4 (35), p. 354–370 (constantes K', T' de l'ordre de l'unité, adaptation à la vitesse par L/U).
- Fossen T. I. (2011). *Handbook of Marine Craft Hydrodynamics and Motion Control*. Wiley, ch. 7 et 12 (modèle de
  Nomoto, régulateur PID de cap, générateur de consigne à accélération limitée, anti-emballement de l'intégrale).
- Åström K. J., Hägglund T. (2006). *Advanced PID Control*. ISA, ch. 3 (intégration conditionnelle, saturation de
  l'intégrale).
- OMI — résolution MSC.64(67), annexe 3, *Performance standards for heading control systems* (tenue et changement de
  cap sans dépassement notable, alarme d'écart de cap, source du cap).
- ISO 11674 — *Ships and marine technology — Heading control systems* (choix de la source du cap, reprise sans
  à-coup).
- Météo-France — bulletins marine côtiers : avis de vent fort (BMS côte) à partir de force 7 ; échelle de Beaufort
  (force 7 : 28 à 33 nœuds ; force 8 : 34 à 40 nœuds).
- Note docs/recherches/j7b_feux_pilote.md (loi 1, banc de la 0.15.1) ; document d'interfaces de J9a.

### Documents utiles
- Anschütz, Kongsberg, Raytheon — manuels de pilotes de cap (réglages RUDDER, COUNTER RUDDER, RUDDER LIMIT, ROT
  limit, choix GYRO/MAG, OFF HEADING alarm), en inspiration.
- Van Amerongen J. (1982). *Adaptive steering of ships — a model reference approach to improved manoeuvring and
  economical course keeping*. Thèse, TU Delft (pilotes adaptatifs, anticipation de barre en changement de cap).
- SIMMAN 2008 — données du KVLCC2 (stabilité de route, spirale) pour une loi propre aux grands navires.
