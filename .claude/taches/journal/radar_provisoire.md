<!-- ETDEL © 2026 — rapport de l'agent capteurs : tâche radar_provisoire (J20, vidéo brute après le changement de consigne) -->
# Rapport : radar provisoire (agent capteurs)

Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar`, branche `chantier/radar`, rien de commité. Consigne suivie : la
tâche, puis le changement d'ETDEL relayé par l'agent principal (ni Navico ni Mayara : vidéo brute en UDP pour Phileas
Radar). Aucun code Navico n'avait été écrit ; Mayara n'a pas été lancé.

## Fichiers
- Nouveau paquet `pytheas/serveur/capteurs/radar/` :
  - `antenne.py` : antenne et émetteur (valeurs sourcées), propagation à deux trajets, équation radar, Albersheim ;
  - `grille.py` : grille 2,5D de la zone (terres, bâtiments, amers, ouvrages), fabriquée dans le processus radar ;
  - `echos.py` : calcul des échos d'un lot de rayons (fonctions pures) ;
  - `video.py` : format binaire, une fonction `coder`, une fonction `decoder` ;
  - `processus.py` : `ServeurRadar` (côté serveur : rappel du thread physique, installation, commandes, arrêt) et
    `boucle_radar` (processus « spawn ») ;
  - `__init__.py`.
- `pytheas/serveur/__main__.py` : options `--radar`, `--radar-video`, `--radar-reglages`, branchement
  (`_demarrer_radar` : rappel dans `salle.rappels_apres_pas`, `installer` dans `salle.installations`), bilan à
  l'arrêt ; refusées par l'essai J0.
- `pytheas/serveur/capteurs/__init__.py` : docstring seulement (le radar n'est importé qu'avec `--radar`).
- `installation/NOTICE_RADAR.md`.
- Images : `D:\CLAUDE_CODE\_SIMU\captures\radar\ppi_3nm_rade_essai.png`, `ppi_3nm_port_zoom.png`,
  `ppi_12nm_zone_essai.png` (vidéo brute reçue par UDP, nord en haut, trait de `zone.toml` en rouge, quais en bleu).
- Outils de contrôle, hors dépôt : `%TEMP%\claude\…\scratchpad\radar\` (`recepteur.py`, `analyse.py`,
  `determinisme.py`, `controles_calcul.py`, `cout.py`, `essai_radar.toml`).

## Antenne et valeurs
Radar de passerelle de référence : **Furuno FAR-2127 + antenne XN24AF** (fiche « Specifications » FAR-2117/2127/2137S).

| Valeur | Retenu | Source |
|---|---|---|
| Fréquence | 9 410 MHz | Furuno |
| Puissance crête | 25 kW | Furuno (FAR-2127) |
| Ouverture H × V | 0,95° × 20° | Furuno (XN24AF) |
| Lobes secondaires (aller) | −28 dB à < 10°, −32 dB au-delà | Furuno (XN24AF) |
| Rotation | 24 tr/min | Furuno |
| Impulsions / répétition | 0,07 et 0,15 µs / 3 000 Hz ; 0,3 / 1 500 ; 0,5 et 0,7 / 1 000 ; 1,2 / 600 | Furuno |
| Bande passante | 40 / 10 / 3 MHz (courte, moyenne, longue) | Furuno (rangement des 6 impulsions : ESTIME) |
| Gain | 26 000/(θH·θV) = 31,4 dB | Skolnik 2001 (fiche muette) |
| Facteur de bruit | 6 dB | ESTIME (fiche muette) |
| Affaiblissements | 31,4 dB | **calé** sur MSC.192(79) (voir contrôles) |
| γ terre / bâti | 0 dB / +6 dB | ESTIME (0 dB retenu car il tient le tableau ; bâti : Nathanson) |
| Portées | 0,25 … 24 NM | MSC.192(79) § 5.10.1 |
| Impulsion « auto » | ≤ 0,75 NM 0,07 ; 1,5 : 0,15 ; 3 : 0,3 ; 6 : 0,7 ; 12 et 24 : 1,2 µs | ESTIME |
| Rayons × cases | 2 048 × 1 024 | consigne (résolution Navico) |
| Position, hauteur | x des yeux (`[postes_de_vue] x`), axe ; toit de la timonerie + 5 m (E-Flexer : 31,6 m) | ESTIME |
| σ navire | 52·f^½·D^{3/2} (Skolnik 1974), D = deplacement_volume × ρ | Skolnik |
| Sommet navire | `franc_bord + chateau_hauteur` ; sans silhouette 0,124·L (E-Flexer) | fiche / ESTIME |
| Balise | 5 m², 3,5 m, sans réflecteur | MSC.192(79) note 3 ; ESTIME (zone.toml ne dit rien du réflecteur) |

Section proposée pour les fiches (l'agent `navires` la posera ; le code la lit déjà si elle est là), E-Flexer :

```toml
[[radars]]
# Antenne radar bande X. ESTIME tant qu'ETDEL ne donne pas la position réelle : au-dessus de la timonerie, 5 m sur
# son toit (26,6 m). Caractéristiques : Furuno FAR-2127 et antenne XN24AF (fiche « Specifications »).
nom = "X"
x = 76.0                       # m, en avant du milieu de Lpp
y = 0.0                        # m, sur tribord
hauteur = 31.6                 # m au-dessus de la flottaison
rotation_tr_min = 24
ouverture_h_deg = 0.95
ouverture_v_deg = 20.0
puissance_kW = 25.0
portees_milles = [0.25, 0.5, 0.75, 1.5, 3.0, 6.0, 12.0, 24.0]
```

## Modèle d'écho (`echos.py`)
- **Terre** : grille 2,5D au pas de 5 m (zone d'essai : 4 800 × 4 800, 0,13 s), hauteur au-dessus de l'eau (cotes de
  `zone.toml` − marée) et classe ; échantillonnée au centre des cases le long de chaque rayon et des voisins couverts
  par le lobe principal ; coques des autres navires ajoutées à pleine hauteur (masquage). Horizon courant avec chute
  r²/(2·4/3·R) ; une case de terre plus haute que l'horizon renvoie σ = γ·(r·Δφ)·∫F⁴ dh sur la face vue, et relève
  l'horizon (ombre). Un plateau vu d'au-dessus renvoie faiblement (face projetée ≈ Δr·sin ψ : modèle à γ constant).
- **Navires et balises** : diffuseurs ponctuels (navire : points sur l'axe, espacés d'un tiers d'ouverture à leur
  distance, σ partagée, hauteur de 0 au sommet ; balise : point à 3,5 m, sans ombre), cachés par l'horizon le long de
  leur gisement, pesés sur chaque rayon par le diagramme complet (lobe gaussien + lobes secondaires).
- **Propagation** : deux trajets sur mer calme, terre sphérique 4/3 R, point de réflexion de Blake, coefficient −1,
  facteur de divergence pris à 1 (avec lui, cibles basses et hautes du tableau OMI s'écartent de 10 % ; sans lui, 3 %).
  Diagramme vertical gaussien 20°.
- **Récepteur** : 1/R⁴, étalement en distance par l'impulsion (case touchée et suivantes sur cτ/2), S/N par impulsion =
  K·Σσ·F⁴·g²/R⁴, bruit gaussien complexe de puissance 1 (enveloppe de Rice), ampli log : dB au-dessus du bruit,
  code = (dB + 10)/0,375 sur 8 bits (−10 à 85,6 dB, ESTIME). **Vidéo brute** : ni gain, ni STC, ni FTC (client).
- **Bruit** : générateur par tour d'antenne, `creer_aleas(graine, navire, ("radar_<tour>",))`, 2 048 × 1 024 × 2
  tirages normaux.
- **Gisement** : rayons balayés jusqu'au pas p = ⌊p·tr/min·2048/(60·50)⌋, entier, sans dérive ; les rayons d'un lot
  sont ceux balayés de l'instantané au suivant, calculés sur lui.
- **Hors calcul** : fouillis de mer (NRL) et de pluie, RACON, SART, échos indirects et multitrajets, secteurs d'ombre
  des superstructures, aspect des navires (σ médiane), lobes secondaires de la terre.

## Format de la vidéo (pour `PROTOCOLE_RESEAU.md`)
UDP, un rayon par datagramme : 48 + 1 024 = **1 072 octets** (< 1 400 : pas de fragmentation ; une perte = un rayon,
gardé du tour précédent par le client). 8 bits par case : 0,88 Mo/s mesuré (7 Mbit/s, 822 rayons/s) ; supportable en
local et sur un réseau filaire 100 Mbit/s, d'où 8 bits plutôt que 4 (finesse de l'ampli log pour le gain et le STC du
client). Petit-boutiste. Port par défaut 47302, adresse 127.0.0.1 (`--radar-video adresse:port`).

| Octets | Type | Champ | Contenu |
|---|---|---|---|
| 0–3 | 4 car. | magique | `PYRV` |
| 4 | u8 | version | 1 |
| 5 | u8 | bits | bits par case (8) |
| 6 | u8 | radar | numéro du radar du navire (0) |
| 7 | u8 | réservé | 0 |
| 8–11 | u32 | balayage | numéro du tour d'antenne depuis le début de l'exercice |
| 12–15 | u32 | pas | numéro du pas de l'instantané du calcul |
| 16–23 | f64 | heure | heure de simulation de cet instantané (s) |
| 24–25 | u16 | gisement | premier gisement, 1/2048 de tour depuis l'avant, sens horaire |
| 26–27 | u16 | rayons | nombre de rayons du datagramme (1) |
| 28–31 | f32 | cap | cap vrai du navire à cet instantané (rad, [0, 2π[) |
| 32–35 | f32 | portée | bord extérieur de la dernière case (m) |
| 36–37 | u16 | cases | cases par rayon (1 024) |
| 38–39 | u16 | impulsion | durée d'impulsion (ns) |
| 40–43 | f32 | zéro | dB au-dessus du bruit du code 0 (−10) |
| 44–47 | f32 | pas_db | dB par code (0,375) |
| 48– | u8 × n | cases | rayons × cases, de l'antenne vers la portée |

Seuil de détection (Pd 0,8, Pfa 10⁻⁴, Albersheim sur les impulsions de l'ouverture) en dB de la vidéo : 1,4 dB
(0,07 et 0,15 µs), 3,4 (0,3), 4,6 (0,5 et 0,7), 6,2 (1,2 µs).

## Interface d'entrée des commandes (pour le message du protocole)
`ServeurRadar.commander(emission=bool, portee_milles=float, impulsion_us=float | "auto")`, appelable de tout thread
(file `multiprocessing` de commande, jamais pleine) ; le processus l'applique au premier rayon calculé après réception
(au plus un lot, 0,1 s simulée) ; valeur refusée : message sur la sortie d'erreur, rien ne change. Aujourd'hui :
`--radar-reglages fichier.toml` (mêmes clés), relu par le processus quand sa date change. Essai : portée 3 → 12 NM
appliquée au lot suivant l'enregistrement du fichier (impulsion 0,3 → 1,2 µs « auto ») ; `emission = false` : plus
aucun rayon.

## Contrôles chiffrés
**Détection, MSC.192(79) tableau 2** (antenne 15 m, bande X, sans fouillis, impulsion 1,2 µs, seuil 6,2 dB ; première
détection en approchant, S/N moyen) :

| Cible | Tableau (NM) | Simulé (NM) | Écart |
|---|---|---|---|
| Petit navire avec réflecteur (7,5 m², 4,0 m) | 5,0 | 4,72 | −5,6 % |
| Bouée avec réflecteur (10 m², 3,5 m) | 4,9 | 4,66 | −4,8 % |
| Bouée typique (5 m², 3,5 m) | 4,6 | 4,28 | −7,0 % |
| Navire de 10 m sans réflecteur (2,5 m², 2,0 m) | 3,4 | 3,20 | −6,0 % |
| Marque de chenal, note 3 (1 m², 1 m) | 2,0 | 2,14 | +6,8 % |
| SOLAS > 5 000 GT (10 m), D = 5 kt (σ 56 400 m²) | 11 | 10,93 | −0,6 % |
| SOLAS > 5 000 GT (10 m), D = 10 kt (σ 160 000 m²) | 11 | 11,37 | +3,4 % |
| SOLAS > 500 GT (5 m), D = 1,2 kt (σ 6 600 m²) | 8 | 7,98 | −0,2 % |
| Côte s'élevant à 60 m | 20 | 19,44 | −2,8 % |
| Côte s'élevant à 6 m | 8 | 7,47 | −6,6 % |
| Côte s'élevant à 3 m | 6 | 5,48 | −8,6 % |

Tout à ±10 %. Méthode du calage : seuil σ·F⁴/R⁴ = 1,15·10⁻¹⁴ m⁻² cherché pour mettre les cinq cibles ponctuelles du
tableau (σ donnés par ses notes) au plus près (±7 %), d'où L = 31,4 dB ; γ = 0 dB vérifié ensuite sur les trois côtes ;
MSC.192(79) ne donne pas le σ des navires SOLAS : avec Skolnik, la distance du tableau est atteinte pour D ≥ 5 kt
(> 5 000 GT) et D ≥ 1,2 kt (> 500 GT), ordres de grandeur de ces tonnages.

**Signes** : navire à 30° tribord, 2 000 m : maximum au rayon 171 = 30,06°. Cap 090, terre au Nord : maximum à
269,1° relatif (terre étendue : maximum pris sur toute la côte ; à 1° de 270°).

**Superposition** (zone d'essai, E-Flexer stoppé à (n 0, e 6 000), cap 090, vidéo reçue en UDP, bord avant = deux
cases de suite ≥ 20 dB, comparé au trait de côte et aux quais de `zone.toml`) :
- 3 NM (case 5,4 m) : 763 rayons ; distance du bord avant au trait le plus proche médiane **5,5 m**, 95 % ≤ 27,7 m ;
  le long du rayon : médiane −4,8 m ;
- 12 NM (case 21,7 m) : 1 120 rayons ; médiane **9,2 m**, 95 % ≤ 30,9 m.
Les grands écarts sont sur les côtes obliques : l'ouverture de 0,95° (66 m d'arc à 4 km) avance l'écho, comme sur un
vrai radar. Écho du Quai du Fond sur son trait (image zoomée).

**Déterminisme** : deux lancements, même scénario : 15 730 rayons communs (même tour, même gisement), **15 730
identiques au bit près**, tous calculés sur le même pas.

**Coût** (ce PC ; un autre processus lourd de Monde tournait en parallèle) :
- un tour (2 048 rayons, zone d'essai, 3 navires, 17 balises) : 0,33 s à 3 NM, 0,37 s à 6 NM, 0,29 s à 12 NM, soit
  13 à 15 % d'un cœur à 24 tr/min ; lot de 82 rayons 12 ms en moyenne, 40 à 65 ms quand le bruit d'un tour est tiré ;
- réseau : 0,88 Mo/s (7 Mbit/s), 822 rayons/s, aucun refusé, aucun manquant dans l'intervalle reçu ;
- thread physique : rappel 4,1 à 4,4 µs en moyenne, 10 µs au plus, une fois tous les 5 pas (≈ 1 µs par pas) ;
  `--duree 20` sans / avec radar : pas moyen 986 et 977 µs / 1 011 et 971 µs, retard max 2,9 et 3,3 ms / 4,7 et
  3,1 ms : pas de différence au-delà de la variation d'un lancement à l'autre ;
- ×10 : physique inchangée (pas moyen 883 µs avec, 840 sans, retard max 20 ms dans les deux cas) ; le processus ne
  suit pas (417 ms par tour) : il saute des instantanés (1 917) et calcule des tours entiers sur le dernier ; 21
  instantanés jetés côté serveur.

## Sur un PC et en réseau
- Un PC : serveur, récepteur de contrôle et vidéo en 127.0.0.1:47302 : éprouvé.
- Réseau : simple envoi UDP vers l'adresse de `--radar-video` ; **non éprouvé** (pas d'autre PC ; je n'ai pas ouvert de
  réception sur l'interface du réseau local pour ne pas déclencher de demande du pare-feu sur l'écran d'ETDEL).
- Cap : dans chaque rayon (cap vrai). Position du navire pour le client radar : non émise par le radar (voir
  questions).

## Limites et ce qui reste
- Fouillis de mer (NRL) et de pluie, RACON, SART, échos indirects, multitrajets, secteurs d'ombre du navire porteur.
- Un radar, un navire, une destination ; réglages non journalisés (rejeu sans vidéo) ; pas de message du protocole.
- Grille tirée de `zone.toml` (la grille du monde la remplacera) ; terre plate à altitude unique : franges de lobes du
  trajet réfléchi en arcs réguliers sur les plateaux (réelles mais exagérées par une terre sans relief) ; crénelage de
  la grille de 5 m sur une côte vue en enfilade (tirets).
- Lobes secondaires au plancher de la fiche sur tout le tour : un grand navire à 1,5 NM laisse un anneau faible
  (≈ 11 dB au-dessus du bruit à 1,2 µs) ; une vraie antenne fait souvent mieux que sa fiche loin de l'axe.
- En surcharge (accéléré), rayons calculés sur le dernier instantané : image continue, déterminisme perdu le temps de
  la surcharge.
- Tests unitaires du périmètre non écrits (pas prévus par la feuille de route à ce stade) ; contrôles par les scripts
  hors dépôt ci-dessus.

## Questions (avec leur défaut)
1. **Plusieurs radars, navires et destinations** : un processus par radar ou un pour tous ; destinations par
   abonnement des clients radar ? Défaut : un processus pour tous les radars, destinations par abonnement, comme les
   états UDP.
2. **Journalisation des réglages radar** pour le rejeu : défaut : réglage reçu journalisé avec le numéro du pas du lot
   qui l'applique, quand le message du protocole existera.
3. **Calage** au minimum de l'OMI (affaiblissements 31,4 dB) ou avec la marge d'un radar réel ? Défaut : minimum OMI.
4. **Réflecteur des balises** (zone.toml muet) : défaut : toutes « typical navigation buoy » sans réflecteur (5 m²,
   3,5 m) jusqu'à `balisage.json` (RADRFL).
5. **Lobes secondaires** : plancher de la fiche partout (anneaux autour des gros navires proches) ou enveloppe
   décroissante au-delà de 10° ? Défaut : plancher de la fiche.
6. **Position et hauteur de l'antenne** de chaque navire : défaut : ESTIME toit de la timonerie + 5 m au droit des yeux,
   remplacée par `[[radars]]` dès qu'ETDEL la donne.
7. **Position du navire pour le client radar** (mouvement vrai, ARPA) : défaut : NMEA de la cabine (GPS), comme un vrai
   radar ; le cap vrai est dans chaque rayon.
8. **Profondeur des cases** : défaut : 8 bits (débit mesuré 7 Mbit/s) ; 4 bits si un réseau Wi-Fi doit porter la vidéo.

## Ce qu'ETDEL doit regarder
Rien dans Mayara (abandonné). Les trois images de `captures\radar\` : vidéo brute telle qu'elle sort de l'antenne
(sans gain ni STC), trait de la carte en rouge : faces des côtes, plateaux plus faibles, ombre derrière les îles, quais
et grues du port, les deux navires (ferry à 30° tribord, chalutier à 30° bâbord, cap 090) et les bouées de la passe,
l'anneau des lobes secondaires du ferry. À juger : aspect général des échos et ordre de grandeur des portées de
détection (calées au minimum OMI).

## Références
### Documents utilisés
- Tâche `.claude/taches/radar_provisoire.md` et changement de consigne d'ETDEL (vidéo brute, sans Navico ni Mayara).
- `docs/00_cadre.md`, `docs/20_instruments.md`, `docs/90_organisation.md`, `docs/recherches/ressources_libres.md`
  § 9.4 et 9.5, `docs/recherches/bridge_command.md` points a, b, e, s.
- OMI — MSC.192(79), annexe 34 de MSC 79/23/Add.2 (tableau 2, § 5.3.1.1, 5.4, 5.10).
- Furuno — FAR-2117/2127/2137S, *Specifications*.
- Skolnik M. I. (2001), *Introduction to Radar Systems*, 3e éd. ; Skolnik (1974), IEEE Trans. AES-10 (2).
- Blake L. V. (1986), *Radar Range-Performance Analysis*.
- Albersheim W. J. (1981), Proc. IEEE 69 (7).
- Code : `pytheas/serveur/salle.py`, `publication.py`, `boucle.py`, `__main__.py`, `scenario/exercice.py`,
  `pytheas/commun/zone.py`, `aleas.py`, `geo.py`, `bibliotheque.py` ; `navires/ferry_eflexer/navire.toml` ;
  `monde/essai/zone.toml`.
### Documents utiles
- CEI 62388 (essais des radars de navire) ; Skolnik (dir.), *Radar Handbook*, 3e éd. (2008) ; Nathanson F. E.,
  *Radar Design Principles* (1991) ; modèle de fouillis de mer du NRL.
