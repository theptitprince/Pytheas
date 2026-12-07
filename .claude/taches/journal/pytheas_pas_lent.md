<!-- ETDEL © 2026 — rapport : Pytheas, réponse du pas et de la charge de l'E-Flexer (diagnostic, agent propulsion) -->
# Pas et charge de l'E-Flexer trop lents : diagnostic

Diagnostic seulement : aucun fichier du dépôt modifié, aucun commit, aucun serveur lancé (simulation hors ligne par le
code du chantier `ecdis`, 0.27.0, modèle du jeu `[machine.dynamique]`, eau profonde et calme). Script jetable dans le
dossier temporaire de session ; relevés JSON dans `%TEMP%\pas_lent\`, journal `%TEMP%\pas_lent_tous.txt`.

## 1. Relevés (mode manœuvre, 172,7 tr/min tenus dans tous les cas)

**Course du pas et charge, vitesse imposée** (pas réel ; P, puissance absorbée par ligne ; La, enveloppe du programme
de charge, en fraction de 12 600 kW) :

| Cas | Ce qui se passe |
|---|---|
| Point fixe, 0 → ±100 % | Pas ±0,475 à 15 s, puis bloqué : P = La·P_max, 60 % à 16 s, 64 % à 60 s. La pleine charge (pas 0,656 au point fixe) n'arrive qu'après 7 à 8 min. |
| Point fixe, +100 → −100 % | Urgence reconnue (levier ≥ +0,5 puis ≤ −0,5 en un ordre) : pas nul à 10 s, −0,60 à 20 s, pleine charge (−0,656, 12 348 kW) à 40 s. |
| 21 nœuds, 0 → +100 % | 60 % de P à 30 s ; 90 % à 367 s ; 97 % à 445 s ; pas 0,945 (bridé par le limiteur) atteint à plus de 90 % en 294 s. |
| 21 nœuds, 0 → −100 % | 60 % à 15 s ; 90 % à 352 s ; pas −0,469 (limiteur) au bout de 7 min. |
| 21 nœuds, +100 → −100 % | Urgence : pas nul à 13 s, −0,469 et 12 348 kW à 45-50 s. |
| Mode combiné | Mêmes durées de charge (enveloppe commune aux deux modes) ; au point fixe 0 → +100 %, 60 % de P à 31 s (régime 70 → 100 % en plus) ; +100 → −62 % en 24 s (urgence). |

**Situation d'ETDEL (navire libre, 21 nœuds, bâbord passé à −100 %, tribord à +100 %)** :

| t après l'ordre | u (nd) | Bâbord : pas ; La ; P | Tribord : pas ; P |
|---|---|---|---|
| bâbord venant de 0 : 15 s | 19,3 | −0,268 ; 0,602 ; 7 536 kW | +0,916 ; 12 348 kW (limiteur) |
| 60 s | 15,9 | −0,469 ; 0,642 ; 8 049 kW | +0,859 ; 12 348 kW |
| 90 s | 14,4 | −0,552 ; 0,668 ; 8 395 kW | +0,837 ; 12 348 kW |
| 300 s | 8,2 | −0,634 ; 0,855 ; 10 772 kW | +0,750 ; 12 348 kW |
| 450 s | 4,7 | −0,650 ; 0,988 ; 12 348 kW | +0,706 ; 12 348 kW |
| bâbord venant de +100 % (urgence) : 50 s | 16,7 | −0,610 ; 1,000 ; 12 272 kW | +0,874 ; 12 348 kW |

La capture d'ETDEL (bâbord −56 %, 8 249 kW = 65,5 % ; tribord +76 %, 12 341 kW) est l'état du cas « bâbord venant de 0
(ou d'un levier glissé) » une minute et demie environ après l'ordre : bâbord tenu par l'enveloppe du programme de
charge, tribord tenu par la régulation de charge (pas rogné à 98 % de 12 600 kW, frottement de ligne 2 %).

**Montée en allure, levier 0 → +100 % sur les deux lignes** (vitesse établie 23,07 nd) :

| Départ | Modèle actuel | Programme de charge neutralisé (essai seulement) |
|---|---|---|
| Arrêt | P 60 % à 16 s, 90 % à 353 s, 97 % à 432 s ; 90 % de la vitesse à 294 s ; u = 7,0 / 12,9 / 20,9 nd à 60 / 120 / 300 s | P 90 % à 11 s, 97 % à 16 s ; 90 % de la vitesse à 200 s ; u = 9,3 / 16,2 / 22,6 nd |
| 10 nœuds (levier 0,33) | P 60 % à 7 s, 90 % à 345 s, 97 % à 424 s ; 90 % de la variation à 325 s ; u = 14,4 / 17,5 / 21,5 nd | P 97 % à 13 s ; 90 % de la variation à 177 s ; u = 16,3 / 20,1 / 22,9 nd |

Le pas plein (0,986, limiteur en route) n'est jamais une butée de temps : sans programme, la pleine puissance arrive en
13 à 16 s et le pas suit ensuite la vitesse (limiteur). Une variante « pas instantané » a été écartée : avec 20 P/D/s,
la zone linéaire du servomoteur (τ ≈ 3 ms) est plus courte que le pas de 20 ms et le pas oscille ; aucun résultat tiré.

## 2. Ce qui fixe la vitesse

1. **Vitesse hydraulique (0,08 P/D/s, ESTIME) : pas la cause.** 0,08/1,1399 = 0,070 de P_D_max par seconde : 0 → ±100 %
   en 14,2 s, +100 → −100 % en 28,5 s (plus 0,7 s de zone linéaire). Seule loi du pas en manœuvre, dans les deux sens.
2. **Programme de charge : la cause.** L'enveloppe `charge_admise` monte de 10 à 60 % en 45 s puis de 60 à 100 % en
   450 s (0,089 %/s), et redescend vers la charge réelle + 10 % en 10 s dès que la charge baisse. Elle est appliquée **dans
   les deux modes** (`pente_charge` ne lit pas le mode). Une ligne au pas nul (charge 25 %, voir § 4) a une enveloppe de
   0,46 : tout ordre depuis le pas nul ou une charge faible plafonne à 60 % au bout de 15 s, puis met 7 min et demie à
   atteindre 100 %. La pente d'urgence (10 → 100 % en 60 s) ne joue que si le levier passe de ≥ +0,5 à ≤ −0,5 **en un
   seul ordre** ; depuis 0, en avant, ou levier glissé au conning (Phileas envoie le levier continu en valeurs
   intermédiaires ; non vérifié en détail), pas d'urgence.
3. **Limiteur de charge (pas rogné) : instantané**, borne la puissance à 98 % de 12 600 kW ; il fixe le pas d'équilibre,
   pas la durée.
4. **Mode combiné :** programme de pas 8 / 16 / 25 / 40 s en avant (0 → 100 % en 40 s), décharge 15 s, hydraulique en
   arrière (0 → −62 % en 8,8 s) et en urgence ; consigne de régime 2 %/s (70 → 100 % en 15 s) ; même programme de charge.

Part de chaque terme dans la montée en allure depuis l'arrêt (90 % de la vitesse à 294 s) : inertie et résistance du
navire, environ 200 s (physique, inchangée) ; programme de charge, environ 95 s ; vitesse du pas et limiteur, moins de
15 s. Depuis 10 nœuds (325 s) : 177 s de physique, environ 150 s de programme de charge.

## 3. Pourquoi la puissance n'est pas égale des deux côtés

À l'équilibre, elle l'est : les deux lignes finissent à 12 348 kW (450 s après un ordre depuis le pas nul, 50 s après
une urgence), avec des pas différents (−0,65 et +0,68 à 600 s) parce que la charge à pas égal dépend de l'écoulement :
c'est le limiteur. La dissymétrie de la capture est transitoire : la ligne en avant garde son enveloppe pleine, la ligne
renversée repart de l'enveloppe du pas nul et suit la pente lente du programme. `fraction_puissance_arriere = 1,0`
n'y est pour rien (mêmes durées en marche avant depuis 0).

## 4. Sources

- **ESTIME** : vitesse du pas 0,08 P/D/s (1,8 °/s mesuré, *Coastal Inspiration*, TSB M11W0211 : 0,069 à 0,088 P/D/s) ;
  références de la note J4 : butée à butée 25 s (Nautical Institute), 21,7 à 27 s (TSB, déduit), 32 s (manuel Lips) ;
  les 28,5 s du modèle y sont. Programme de pas Berg ERC3000 (exemple de réglage). Décharge 15 s (Wärtsilä 46F).
- **ESTIME, à revoir** : programme de charge lu sur la fig. 16 du guide MAN 48/60CR (moteur d'une autre marque ; le
  diagramme MaK M43C est illisible, note J4 § 4.4), appliqué tel quel au mode manœuvre. La note J4 § 5.1 dit pourtant
  que la poussée monte plus vite en mode manœuvre (ERSIM ; van Beek 2004), et ETDEL a décidé le 11/11/2026 la vitesse
  hydraulique seule pour le pas en manœuvre : le programme de charge annule en pratique cette décision.
- **Mesures d'ETDEL notées** : pas de 0 à 100 % dans les deux sens en manœuvre, rapport quasi 1:1 (§ 5.4, note
  `eflexer_pas_symetrique.md`) ; aucune durée de course ni de prise de charge mesurée.
- Commentaire périmé dans `navire.toml` (« butée avant → butée arrière en 23 s ») : vrai avec −0,62 ; avec −1,0 c'est
  28,5 s.
- À vérifier hors de ce sujet : au pas nul, la ligne absorbe 3 137 kW (25 %) au point fixe comme à 21 nœuds ; la note J4
  (Hawdon 1976) parle d'un couple au pas nul « faible ». C'est ce qui met l'enveloppe à 0,46 au départ.

## 5. Proposition (rien n'est changé)

1. **Programme de charge réservé au mode combiné** (comme le programme de pas, décision du 11/11/2026). En manœuvre,
   seulement la régulation de charge (pas rogné), bornée au plus par la pente d'urgence déjà dans la fiche (10 → 100 % en
   1 min, MAN 48/60CR, ESTIME). Effet attendu, d'après la variante neutralisée : pleine puissance en 15 s environ au lieu
   de 7 min, 90 % de la vitesse en 200 s environ au lieu de 294 s depuis l'arrêt. À valider au banc : E4-7 (arrêt
   d'urgence), E4-10, E4-13 (crabe : les poussées au point fixe montent de 60 % à la pleine charge), fiche de manœuvre.
2. En mode combiné, reconnaître l'urgence sur une course du levier de ≥ +0,5 à ≤ −0,5 en quelques secondes et non en
   un seul ordre (levier continu du conning).
3. Corriger le commentaire des 23 s ; ne pas toucher à 0,08 P/D/s sans mesure.

## 6. Question pour ETDEL (avec défaut)

Sur l'E-Flexer en mode manœuvre, levier 0 → +100 % (et 0 → −100 %) : combien de secondes jusqu'au pas plein à
l'indicateur, puis jusqu'à la charge moteur pleine ? Le pupitre signale-t-il un programme de prise de charge en
manœuvre ? **Défaut :** aucun programme lent en manœuvre ; pente d'urgence (1 min de 10 à 100 %) au plus ; vitesse du
pas inchangée (0,08 P/D/s, butée à butée 28,5 s).

## Références

### Documents utilisés
- `docs/00_cadre.md` ; `docs/10_physique.md` § 5.4 ; `docs/90_organisation.md`.
- `docs/recherches/j4_arriere_basse_vitesse.md` § 4.4, § 5.1 à 5.4 ; `docs/recherches/eflexer_pas_symetrique.md` § 4, § 5.
- Code du chantier `ecdis` : `pytheas/serveur/physique/machine.py`, `helices.py` ; `navires/ferry_eflexer/navire.toml` ;
  `pytheas/banc_essais/arriere.py`, `essais_j4.py` ; `Phileas/poste/commandes.gd` (levier continu).
- TSB Canada, rapport M11W0211 (*Coastal Inspiration*) ; Everllence/MAN, *48/60CR Project Guide*, fig. 16 ; Wärtsilä,
  *46F Product Guide* § 2.2 ; Berg Propulsion, *ERC 3000 Operation & Service Manual* (tous lus par la note J4).

### Documents utiles
- Guide de projet MaK M43C (diagramme de prise de charge, illisible dans la version lue) : à retrouver lisible.
- Hawdon L., Carlton J.S., Leathard F.I. (1976), *The analysis of controllable pitch propeller characteristics at
  off-design conditions*, Trans. I. Mar. E. 88 (couple au pas nul).
- van Beek T. (2004), *Technology guidelines for efficient design and operation of ship propulsors* (modes combiné et
  régime constant).
