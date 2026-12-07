<!-- ETDEL © 2026 — note de construction de la 0.18.0 (J10) : navires PNJ cinématiques à trajectoires, livrées, chaîne d'import des modèles 3D -->
# 0.18.0 (J10) — Navires PNJ à trajectoires, livrées, chaîne d'import des modèles 3D

Consigne : PNJ (navires sans cabine) ajoutés, retirés et routés par l'instructeur, en préparation et en direct
(question 132) ; feux et marques ; plusieurs livrées par modèle ; chaîne d'import des modèles 3D téléchargés, sans
rien télécharger. **Décision d'ETDEL du 02/11/2026 (reprise de J10) : les PNJ sont cinématiques** (allègement du
processeur) : vitesse donnée, route géométrique, virages en arcs, accélérations douces, mouvements illustratifs ; pas de
barre, d'hélice ni de modèle MMG. Le pilote de route physique de la première version de J10 est retiré.

Code : `pytheas/serveur/trafic/cinematique.py` (PNJ cinématiques), `pytheas/serveur/monde.py` (PNJ, routes, PNJ en
direct, feux), `pytheas/serveur/feux_navire.py` (règle des feux des PNJ), `pytheas/serveur/scenario/exercice.py`
(`preparer_pnj`, livrées, routes des scénarios), `pytheas/serveur/publication.py` (état d'un PNJ),
`pytheas/serveur/salle.py`, `reseau.py`, `journaux.py`, `pytheas/outils/rejouer.py`, `pytheas/commun/protocole.py` et
`PROTOCOLE_RESEAU.md` ; `phileas/instructeur/pnj/` (panneau, éditeur et tracé des routes), `phileas/reseau/` ;
`phileas/navires3d/livree.gd` et les tables `[apparence.livrees.*]` ; `pytheas/outils/importer_modele.py`,
`modele3d_*.py`, `phileas/navires3d/modele_tiers.gd`, `phileas/outils/exporter_navire.gd`. Scénario d'essai :
`bibliotheque/scenarios/essai_pnj.toml`.

## 1. PNJ, routes et déroulé

- **PNJ** : tout navire sans cabine. Il ne suit pas la physique : ni RK4, ni barre, ni machine, ni évaluation de
  module ; il reste un objet du monde (position, cap et vitesses publiés ; poste instructeur, vues 3D, AIS des
  cabines ; contacts examinés : un abordage avec un navire d'élève ou un échouage le fige, comme convenu). Un navire de
  cabine reste physique, au bit près comme en 0.17.0 (essai `test_navire_de_cabine_au_bit_pres_avec_ou_sans_pnj`).
- **Cinématique pure** : ni le vent ni le courant ne déplacent un PNJ ; la vitesse donnée est sa vitesse fond, dans
  l'axe (pas de dérive) ; le vent ne change que l'amplitude de ses mouvements illustratifs.
- **Préparation** : en préparation, il est dans la préparation (message `preparation`, ou `pnj` et `route`) ; au
  lancement, `charger_exercice` ne cherche plus son point d'autopropulsion et n'établit ni machine ni actionneurs : état
  de départ à sa position, son cap et sa vitesse (u), actionneurs nuls, aucun ordre ; le modèle du navire
  (`ModeleNavire`) est construit (description, commandes) mais jamais évalué. En cours (en pause ou non), `pnj`
  « ajouter » le prépare en quelques millisecondes (`preparer_pnj` ; l'E-Flexer demandait 8,9 s avec le point
  d'autopropulsion et la table du pilote de route) ; il entre au monde **au début du pas suivant**
  (`Monde.ajouter_en_direct`), avec son état de départ complet écrit au journal (`{"genre": "pnj", "action":
  "ajouter", "description": {navire, état, ordres}}`, ordres vides) : le rejeu relit cet état tel quel et retrouve la
  session au bit près (essai `test_rejeu_au_bit_pres_avec_pnj_en_direct`). En pause, l'état publié le montre aussitôt
  (aperçu des dépôts). Retrait : au début du pas suivant, journalisé.
- **Route** (objet du protocole, inchangé) : 1 à 50 points tournants (plan de calcul), vitesse du premier segment,
  vitesse du segment qui part de chaque point (null : inchangée), attente au point, rayon **ou** angle de barre de
  giration (automatique sinon), départ à une heure d'exercice, fin : stopper, boucler, disparaître, mouiller (J14 :
  s'arrête en attendant). Une route donnée en direct remplace la précédente et le suivi repart du point 0 ; « sans
  route » : la clé est retirée, le PNJ garde cap et vitesse. Une route n'est admise que pour un PNJ.
- **Monde** : chaque pas, après les environnements locaux (calculés pour tous les navires, dans le même ordre :
  contacts, générateurs) et l'examen des contacts, chaque PNJ non figé avance par `cinematique.avancer_pnj` (fonction
  pure de son état, de l'heure et du vent effectif du pas : rejouée sans journal propre) ; un PNJ figé reste figé (route
  suspendue) ; ses ordres éventuels sont sans effet ; le pilote automatique ne le conduit pas.
- **Scénario** : `[[navires]] livree` et `[navires.route]` (`vitesse_noeuds`, `depart_s`, `fin`,
  `[[navires.route.points]]` en WGS84 : `lat`, `lon`, `vitesse_noeuds`, `attente_s`, `rayon_m` ou `barre_deg`) ; la
  route part dès le pas 0, sans journal (le scénario la porte).
- **Sessions antérieures** : une session de version antérieure à la 0.18.0 se rejoue avec ses navires non joués
  physiques (`charger_exercice(..., pnj_physiques=True)` : point d'autopropulsion, RK4, pas de feux automatiques), comme
  quand elle a été jouée.

## 2. Modèle cinématique (`pytheas/serveur/trafic/cinematique.py`)

Fonctions pures ; état dans `EtatNavire` : η = (n, e, z, φ, θ, ψ_g), ν = (u, 0, ẇ, p, q, r) ; suivi de route dans
`discrets["route"]` (JSON pur : route canonique, phase, point visé, vitesse du segment, virage et rayon en cours, heure
d'attente, tours, disparu) ; mouvements dans `discrets["mouvements"]` (phases, pulsations relatives, hauteur de mer).
Paramètres du navire (`ParametresCinematiques`) tirés de navire.toml : Lpp, B, d, déplacement, période de roulis.

**Vitesse.** u va vers la vitesse voulue U_c à accélération a et décélération d bornées. U_c : vitesse du segment ;
avant un point plus lent : U_c = min(U, √(U_s² + 2·d·s)), s distance au début du virage du point (où la vitesse
change) ; avant un point d'arrêt (attente, fin « stopper » ou « mouiller ») : U_c = min(U, √(2·d·s)), s distance au
point ; profils suivis en temps discret (u₁² = U_s² + 2·d·(s − ½·(u₀ + u₁)·dt) : sur le profil, u baisse de d·dt par
pas exactement). Un arrêt demandé trop court (route donnée tard) se fait à 3·d au plus, et le navire est posé au point
s'il y arrive encore en erre. Distance parcourue par pas : ½·(u₀ + u₁)·dt.

**Trajectoire.** Route droite : cap = relèvement du point visé. Point tournant B (Δχ) : cercle de rayon R tangent aux
deux segments ; virage commencé à t = R·tan(|Δχ|/2) avant B, borné à la longueur du segment de sortie (à sa moitié si
le point suivant tourne aussi ; rayon ramené à t/tan(|Δχ|/2), au moins R_min, s'il ne tient pas) ; le point suivant
devient le point visé, sa vitesse s'applique, et le navire tourne au taux u/R jusqu'à relever ce point droit devant :
sur le cercle tangent, c'est exactement le point de tangence du segment de sortie. Arcs intégrés exactement (centre,
rayon, angle), le pas découpé aux événements (début et fin du virage, arrivée). Hors point tournant (engagement d'une
route, reprise après une attente, retour après un déplacement ou une libération) : virage au rayon de reprise
R(30°) vers le point visé jusqu'à le relever droit devant, puis droite (trajectoire « arc puis droite » de Dubins) ;
point dans le cercle de giration : droit devant jusqu'à ce qu'il en sorte ; point par le travers ou en arrière à moins
de L : réputé passé (L/2 pour un point d'arrêt : arrivé).

**Rayons.** R(δ, U) = max(L/(K′·δ), 1,5·L, U·20 s) : réponse établie du premier ordre de Nomoto (r′ = r·L/U = K′·δ,
d'où R/L = 1/(K′·δ)) ; giration la plus serrée 1,5·L (diamètre de giration établie de 3·L, sous le diamètre tactique de
5·L de la norme de manœuvrabilité de l'OMI) ; taux de giration au plus 1/20 rad/s (2,9 °/s, petits navires rapides).
Point avec `rayon` : ce rayon (au moins 1,5·L) ; avec `barre` : R(δ) ; sinon automatique R(10°) ; U : plus grande des
vitesses des segments d'entrée et de sortie. Rayons du banc : KVLCC2 917 m, ferry de 100 m 286 m, E-Flexer 580 m,
chalutier de 16 m 82 m à 8 nœuds (terme U·20 s), 51 m à 5 nœuds.

**Chronologie et fins.** « depart » : avant l'heure, le navire casse son erre (d) et attend, cap tenu ; « attente » :
arrêté au point, il attend `attente` s, puis reprend son erre en virant vers le point suivant ; « fin » : « stopper » et
« mouiller » : arrêt au dernier point, cap tenu ; « boucler » : le dernier point tourne vers le point 0 (une route
d'un seul point n'a rien à boucler : comme « stopper ») ; « disparaitre » : passe le dernier point à sa vitesse, puis
retrait au pas suivant. Événements : depart, point, attente, reprise, fin, disparaitre (genre « route »).

Constantes (ESTIME sauf mention) :

| Constante | Valeur | Méthode |
|---|---|---|
| Accélération douce | 0,025·(21 617 m³/∇)^⅓ m/s², ≤ 0,15 | ferry de 200 m de 0 à 20 nœuds en 7 min ; racine cubique du déplacement (une longueur) : KVLCC2 0,0103, ferry de 100 m 0,041, E-Flexer 0,025, chalutier 0,14 |
| Décélération douce | 0,035·(21 617 m³/∇)^⅓ m/s², ≤ 0,15 | ferry de 200 m de 20 nœuds à l'arrêt en 5 min (ordre de l'arrêt « normal » du pilote physique de la première version : 0,0345) ; KVLCC2 0,0144 (15 nœuds cassés en 9 min, 1,1 mille), ferry 0,058, E-Flexer 0,035, chalutier 0,15 |
| Décélération d'un arrêt trop court | 3·d | marge, seul cas d'arrêt plus vif |
| Coefficient de bloc sans `deplacement_volume` | 0,7 | repli |
| K′ (Nomoto) | 2 | milieu de la plage 1,5 à 3 des navires de commerce (Nomoto et al. 1957 ; Fossen 2011, § 7.2) |
| Barre maximale | 35° | SOLAS II-1, règle 29 |
| Barre du rayon automatique | 10° | « barre dix » des ordres à la barre |
| Barre de la giration de reprise | 30° | giration franche, comme la reprise du pilote physique de la première version |
| Rayon minimal | 1,5·L | diamètre de giration établie 3·L, sous les 5·L de l'OMI (MSC.137(76)) |
| Taux de giration maximal | 1/20 rad/s | petits navires rapides |
| Point réputé passé | par le travers ou en arrière à moins de L (point d'arrêt : L/2) | marge |

### Mouvements illustratifs

Ni houle physique ni réponse calculée (J13) : mouvements pour la vue, déterministes et rejoués (phases tirées une fois
de la graine de l'exercice et du nom du navire, `discrets["mouvements"]`, avancées chaque pas de ω_e·dt).
- **Mer du vent** : celle de la vue 3D (`phileas/poste/vue3d/etat_mer.gd`) : force de Beaufort continue
  v = 0,836·B^1,5 (OMM) ; Hs = hauteur probable des vagues de la table de Beaufort de l'OMM interpolée selon B (haute
  mer, mer établie ; **sans l'abri du fetch** que la vue applique au navire joué) ; période de pic Tp = 4·√Hs
  (DNV-RP-C205, § 3.5.5, ESTIME de la vue) ; la mer suit le vent en 30 s (comme la vue), établie dès le départ au vent
  initial ; vagues qui vont où va le vent (convergence des méridiens négligée).
- **Trois trains de vagues** (pulsations 0,8, 1 et 1,25·ω_p, tirées à ±5 %, poids 0,25, 0,5 et 0,25 de la variance :
  hauteur significative Hs) ; rencontre ω_e = ω − k·u·cos μ (μ : direction des vagues sur le cap ; k = ω²/g).
- **Pilonnement et tangage** quasi statiques d'un caisson L × B × d (moyenne de l'élévation et de la pente sur la
  flottaison : sinc(k·cos μ·L/2), g₃(x) = 3·(sin x − x·cos x)/x³), réduits par l'effet de Smith e^(−k·d) : forme
  simplifiée des expressions de Jensen, Mansour et Olsen (2004), sans amplification dynamique (ESTIME) ; un grand navire
  filtre les vagues courtes.
- **Roulis** : oscillateur du premier mode sous la pente de travers effective 0,7·a·k·sin μ (ordre du coefficient r du
  critère météorologique du Code IS 2008), réponse 1/√((1 − Λ²)² + (2·ζ·Λ)²), Λ = |ω_e|/ω_φ, ζ = 0,1 ; période propre
  T_φ = 2π·k_xx/√(g·GM) ([roulis] GM et [masse] k_xx, inertie ajoutée comprise : KVLCC2 20,9 s, ferry de 100 m 13,5 s,
  E-Flexer 16,8 s), sinon formule de l'OMI (Code IS 2008, 2.3.4) ou GM = 0,09·B et k_xx = 0,4·B (chalutier : 7,1 s).
- **Bornes** (illustration) : somme des amplitudes ≤ 20° en roulis, 8° en tangage. Sans vent, mer plate.
- **Publiés** : roulis en `gite` et `p` ; pilonnement et tangage dans η et ν (z, θ ; ẇ, q), pas encore dans le
  protocole (proposition à l'agent principal : champs facultatifs `pilonnement` et `tangage` du message monde).
Valeurs du banc par vent de 30 nœuds (force 7, Hs ≈ 4 m) : KVLCC2 0,21° / 0,17° / 0,37 m (roulis, tangage, pilonnement
maximaux), ferry de 100 m 2,4° / 2,2° / 1,6 m, E-Flexer 1,1° / 0,8° / 1,4 m, chalutier 16° / 7,4° / 2,0 m.

### Ce que publie un PNJ ; AIS

Publication (`publication._navire_pnj`, sans évaluation de module) : position, caps, u (vitesse fond dans
l'axe), v nul, r, vitesse et route fond, vitesse surface (u moins le courant au milieu), v_avant et v_arriere, gîte et
vitesse de roulis, `barre_ordonnee` et `regime_ordonne` nuls, `barres` et `regimes` vides (ni pas, ni leviers, ni
propulseurs, ni air de lancement), hauteur sous quille et sondes, figé, feux, marques, route, alertes. **AIS** : les
cabines reçoivent les VDM des PNJ comme ceux des autres navires (transpondeur en service par défaut ; vérité tirée de
l'état publié ; essai `test_pnj_visible_par_l_ais_des_cabines`).

## 3. Banc géométrique et coût

`tests/validation/banc_cinematique.py`, essais `tests/validation/test_cinematique_0180.py` (ferry rapide, tous les
navires en lent) et `tests/noyau/test_cinematique_pure.py`. PNJ seul dans le monde (zone d'essai) ; même route pour
chaque navire, réduite à sa longueur : départ au 270 sur le premier segment, +30°, +60° avec changement de vitesse,
−90°, attente de 120 s, cap au 180, −45°, arrêt final ; vitesses : KVLCC2 8 puis 6 nœuds, ferry de 100 m 14 puis 9,
E-Flexer 18 puis 12, chalutier 8 puis 5 ; calme, puis vent de 30 nœuds du 000 et courant de 2 nœuds au 090.
Trajectoire, vitesses et événements identiques au bit près avec et sans vent (seuls les mouvements changent).

| Navire (L) | Écart latéral max (droites) | Écart au cercle tangent max | Rayon réalisé / voulu | Début du virage (écart à R·tan(Δχ/2)) | Sortie du virage (cap, latéral) | a et d max / bornes | Taux max / (u/R_min) | Attente : arrêt, durée | Reprise (écart max) | Arrêt final | Durée |
|---|---|---|---|---|---|---|---|---|---|---|---|
| KVLCC2 (320 m) | 2,6·10⁻⁵ m | 8,1·10⁻⁷ m | 1,000000 | 0,06 m | 1,4·10⁻¹²°, 5,3·10⁻¹¹ m | 1,000 ; 1,000 | 1,000 | 0 m, 120,02 s | 480 m | 0 m | 7 798 s |
| Ferry de 100 m | 2,6·10⁻⁵ m | 8,0·10⁻⁷ m | 1,000000 | 0,02 m | 2,0·10⁻¹³°, 2,9·10⁻¹² m | 1,000 ; 1,000 | 1,000 | 0 m, 120,02 s | 150 m | 0 m | 1 714 s |
| E-Flexer (202,5 m) | 1,3·10⁻⁵ m | 4,0·10⁻⁷ m | 1,000000 | 0,08 m | 0°, 5,9·10⁻¹³ m | 1,000 ; 1,000 | 1,000 | 0 m, 120,02 s | 304 m | 0 m | 2 661 s |
| Chalutier de 16 m (15 m) | 5,2·10⁻⁶ m | 3,1·10⁻⁷ m | 1,000000 | 0,03 m | 7,1·10⁻¹³°, 9,4·10⁻¹³ m | 1,000 ; 1,000 | 0,437 | 0 m, 120,02 s | 51 m | 0 m | 547 s |

Écarts aux arrondis près ; début du virage relevé à la fin du pas où il a lieu (au plus u·dt) ; durée d'attente : 120 s
et un pas (l'arrêt compte à la fin du pas d'arrivée) ; reprise : écart au segment qui part du point d'attente pendant le
virage de reprise depuis l'arrêt (rayon R(30°) = 1,5·L pour les trois grands navires ; chalutier : 51 m, terme U·20 s
à 5 nœuds) : le navire repart d'un arrêt cap au 270 vers un segment au 180, il ne peut pas virer sur place. Erre au
pas d'arrivée à un point d'arrêt : 0,000 à 0,004 nœud. Critères des essais : écarts ≤ 1 mm, rayon à 10⁻⁶ près, début
du virage à u·dt près, bornes de a, d et du taux tenues à 10⁻⁶ près, arrêts à 1 mm, reprise ≤ R(30°) ; tous tenus.

**Coût par pas** (PC de développement) : un PNJ physique de la première version (RK4, modules, pilote de route)
coûtait 543 µs (KVLCC2), 624 µs (ferry de 100 m) et 801 µs (E-Flexer) par pas de 20 ms, environnement et contacts
compris ; un PNJ cinématique coûte 89 à 95 µs dans les mêmes conditions (monde à un navire joué ; dont environ 70 µs
d'environnement local et de contacts, communs à tout navire), soit 6 à 9 fois moins. Le seul pas cinématique
(`avancer_pnj`) : 2,2 µs sans route ni mer, 5,6 à 7,8 µs en route par calme, 15 à 20 µs en route avec la mer du vent
(trois trains). Scénario `essai_pnj` (E-Flexer joué et trois PNJ en route) : 600 s de simulation en 24,5 s (72,6 s avec
les PNJ physiques). Chargement d'un exercice avec un E-Flexer PNJ : 0,03 s (8,9 s).

## 4. Feux et marques des PNJ

Règle simple (`feux_navire.feux_pnj`, RIPAM règles 20, 23, 27, 30), refaite chaque pas par le monde (fonction de
l'état, de l'heure d'éclairage et de la visibilité journalisées : rejouée sans journal propre) :
- feux allumés du coucher au lever du soleil (hauteur du centre sous −0°50′ à l'heure d'éclairage, Meeus 1998, ch.
  15) et par visibilité réduite (moins de 2 milles, ESTIME : seuil courant des consignes de passerelle) ; éteints
  sinon ;
- en route (y compris stoppé en fin de route) : feux de mât avant et arrière, feux de côté, feu de poupe ; aucune
  marque ;
- échoué (figé par un échouage) : deux feux rouges superposés et feux de mouillage ; trois boules ;
- figé par un autre contact (abordage, défense, ouvrage) : non maître de sa manœuvre, deux feux rouges ; deux boules ;
- au mouillage : J14.
Vérifié de nuit depuis l'aileron bâbord de l'E-Flexer (capture `pnj_aileron_babord_nuit.png` : feux de mât et feu de
côté vert du ferry qui passe au sud de sa route, fenêtres éclairées) et depuis la timonerie (`pnj_passerelle_nuit.png`).

## 5. Livrées (agent livrées)

Cinq livrées nommées par modèle (`[apparence.livrees.<nom>]`, seules les clés qui diffèrent ; inventées, sans nom ni
logo ; un commentaire d'inspiration générale par table) :
- KVLCC2 : `bleu_nuit`, `bordeaux`, `anthracite_orange`, `rouge_navette`, `vert_sombre` ;
- ferry de 100 m : `blanc_bleu`, `rouge_ile`, `noir_rouge`, `vert_cotier`, `gris_fret` ;
- E-Flexer (sans les rubans ondulés) : `marine_integrale`, `atlantique_blanc`, `vert_insulaire`, `anthracite_orange`,
  `affretement_blanc`.
Aucune clé nouvelle (`livree.gd` réécrit autour de tables de clés connues ; `gabarit` ignoré dans une livrée nommée).
Choix : par l'instructeur, ou « hasard » : tirage déterministe (graine du scénario et modèle, ou graine et nom du
navire pour un PNJ ajouté en direct) parmi la livrée par défaut et les livrées nommées, sans reprendre une livrée déjà
prise par un navire du même modèle tant qu'il en reste. Le serveur publie la livrée appliquée (`navires[].livree`) et
sa seule table (`apparence.livrees`) : publier les cinq alourdirait le message navires de 1,4 à 2,6 ko par navire.
Captures : `captures/0.18.0/livrees_<modele>_*.png` et planches.

## 6. Chaîne d'import des modèles 3D (agent chaîne d'import)

Rien n'a été téléchargé. Essai de bout en bout sur nos propres modèles exportés en glb
(`phileas/outils/exporter_navire.gd`), « déguisés » (tournés, passés en pouces, décalés, avec un plan d'eau, un socle
et une caméra) puis réimportés comme modèles tiers.
- `python -m pytheas.outils.importer_modele <navire> [<fichier>] [options]` (numpy et bibliothèque standard) : lecture
  glTF 2.0 (glb, gltf, tampon en fichier ou base64) et Collada (dae, kmz, zip) ; nettoyage (noms : eau, socle, plan…,
  formes : plan mince débordant, bloc sous le navire, objet éloigné ; `--retirer`, `--garder`, `--seulement`) ;
  orientation (axe long par composantes principales, étrave reconnue au bout le plus fin et au bulbe ; `--haut`,
  `--etrave`, `--lacet`) ; échelle sur L_OA, largeur sur B à part si l'écart dépasse 2 % ; flottaison au tirant
  d'eau ; **passerelle remplacée** pour un navire pilotable (triangles du volume de notre timonerie et de nos ailerons
  retirés, notre passerelle posée par Phileas) ; matériaux unis fusionnés (couleur dans les sommets), textures gardées
  telles quelles (aucune cuisson : pas de bibliothèque d'images, règle 11) ; LOD0 au budget (60 000 triangles par
  défaut), LOD1 et LOD2 (10 000 et 2 000) par regroupement de sommets et quadriques d'erreur, passage à 6 et 25 fois
  L_OA ; nœuds des feux (`feu_<nom>`, relevés au-dessus d'une superstructure) et drisse des marques ; écriture de
  `modeles_tiers/<navire>/modele_importe.glb` et `manifeste.json`.
- Phileas Vue : modèle tiers s'il est trouvé et permis (`ModeleTiers.construire_navire` ; réglage « Modèles 3D
  téléchargés » du menu Réglages, `--modeles-tiers oui|non`, `user://rendu.cfg`), sinon nos modèles (secours) ;
  dossiers cherchés : `PYTHEAS_MODELES_TIERS`, puis à côté de l'exécutable et deux niveaux au-dessus, puis la racine du
  dépôt ; paquet `modele.pck` monté s'il est là ; remis à l'échelle si navire.toml a changé depuis l'import.
- Essai : E-Flexer 29 610 triangles exportés en 189 ms, réimporté en 1,0 s (LOD0 19 659, LOD1 4 901, LOD2 1 480 ;
  largeur 27,79 m pour 27,80 ; 1 051 triangles de passerelle retirés) ; KVLCC2 56 413 triangles, 1,55 s (LOD 55 525,
  9 868, 1 843) ; 338 000 triangles ramenés à 59 000 en 5,9 s. Captures `import_*.png` (modèle généré et réimporté
  côte à côte : même silhouette, échelle, flottaison ; notre passerelle en place).
- Limites : pas de découpe des triangles à la frontière de la passerelle retirée ; pas de détection des intérieurs
  cachés ; liseré irrégulier à la flottaison aux LOD lointains ; pas de fenêtres éclairées la nuit sur un modèle tiers ;
  une timonerie du modèle placée ailleurs que la nôtre reste (à retirer par `--retirer`) ; un modèle tiers porte sa
  seule livrée.
- Liste des téléchargements proposés : `docs/questions_en_attente.md`, question 162.

## 7. Poste instructeur (agent poste instructeur)

Panneau de droite en deux pages, « Général » et « PNJ et routes ». Ajout : modèle, livrée (« Au hasard » par défaut),
cap vrai, vitesse (10 nœuds proposés), « Placer sur la carte » puis clic (silhouette au curseur, Échap annule).
Liste des PNJ (phase publiée, résumé de la route, livrée), retrait. Éditeur de route sur un brouillon : « Tracer »
(clic : point après le point choisi ; glisser : déplacer ; Suppr : supprimer ; élastique avec route vraie et distance
en milles), vitesse du premier segment, départ (hh:mm:ss d'exercice), fin, réglages du point (nouvelle vitesse,
attente en minutes, giration automatique, rayon en milles ou barre en degrés), « Appliquer » (un seul message route :
le journal ne garde pas chaque point posé), « Sans route », « Annuler ». Carte : routes de tous les PNJ, points
numérotés, sens, départ en tirets, segments parcourus pâlis, point visé cerclé, fin marquée (barre, croix, ancre),
attente encadrée, PNJ choisi en orange. Captures `instructeur_trace_route.png` et `instructeur_carte_routes.png`
(salle et état fabriqués, sans serveur).

## 8. Protocole et publication

Ajouts compatibles (PROTOCOLE reste 1, détail dans `PROTOCOLE_RESEAU.md`) : messages `pnj` et `route`, objet route,
`preparation.navires[].livree` et `.route`, `salle.routes`, `salle.bibliotheque.navires[].livrees`,
`navires[].livree`, `apparence.livrees`, `etat.navires[].route`. **Découpage des datagrammes** (question 148) : un
état ou un monde qui dépasse 8 192 octets part en plusieurs datagrammes de même pas et de même en-tête (`partie`,
`parties`), réunis par Phileas (publié une fois toutes les parties reçues ; plus ancien écarté ; incomplet dépassé
abandonné) ; un état qui tient dans un datagramme est inchangé à l'octet près. Trames d'exemple : 11 valides et 11
refus nouveaux, lus à l'identique par Python et Phileas.


## 9. Essais

Python : `tests/noyau/test_pnj_0180.py` (monde : PNJ cinématiques sans RK4 ni ordres, navire de cabine au bit près
avec ou sans PNJ, session antérieure à PNJ physiques, routes, sans route, figé, disparaître, déterminisme et
restauration, publication sans évaluation de module, AIS des cabines ; feux ; PNJ en direct ; livrées ; scénario et
salle ; découpage ; rejeu au bit près ; bout en bout avec le vrai serveur, lent : entrées pnj et route du journal
comparées par pas, un même pas écrivant pnj d'abord), `tests/noyau/test_cinematique_pure.py` (fonctions pures,
paramètres, rayons, segment et arc exacts, virage vers un point en arrière, point dans le cercle de giration,
accélérations et arrêt au point, départ et changement de vitesse, fins, mer du vent, mouvements déterministes et selon
la taille, trajectoire indépendante du vent), `tests/validation/test_cinematique_0180.py` (banc du ferry avec et sans
vent, déterminisme et restauration, fins dans le monde, coût ; lents : banc de tous les navires),
`tests/noyau/test_livrees_0180.py`, `tests/outils/test_importer_modele.py`, `tests/noyau/test_j8_apparence.py` (livrée
publiée). Retirés avec le pilote de route physique : `tests/noyau/test_route_pure.py`, `tests/validation/banc_route.py`,
`tests/validation/test_route_0180.py`. GDScript (GUT) : `test_protocole_0180.gd`, `test_instructeur_0180.gd`,
`test_livrees_0180.gd`, `test_modele_tiers_0180.gd`, `test_exemples_protocole.gd`.

## 10. Navire de pêche `peche_chalutier` (reprise du 02/11/2026, décision 4 d'ETDEL)

Chalutier coquillier de 15,95 m de la Manche (plans Coprexma), le chalutier côtier le plus courant : navire type
*Mère du Christ II* (Boulogne, 2024 : 15,95 × 7,20 m, tirant d'eau 3,2 m, lège 102 t, 330 kW), jumeau *Télémaque*
(Piriou 2019 : Cummins KTA 19 de 323 kW, hélice fixe de 2,0 m en voûte, étrave inversée sans bulbe), vitesse du
*Yaka II* (335 kW, 9,5 nœuds). Condition de jeu ESTIME : 120 t, Lpp 15,0 m, B 7,0 m, tirant d'eau moyen 2,6 m, C_b
0,43. Dérivées de Kijima (1990) ramenées au chalutier de référence de Kim et Lee (2021) ; termes non linéaires et
masses ajoutées par rapport au KVLCC2 ; résistance de Holtrop et Mennen, résistance de vagues × 2,15 pour tenir 9,5
nœuds (gros calage, consigné) ; hélice série B, P/D 0,65 ; inverseur-réducteur ; safran 2,5 m² (DNV), 6°/s, 35° ;
3DDL. Tout est hors du domaine des formules (L/B 2,1) : limite principale.

| Essai (9,5 nœuds, sans vent) | Tribord | Bâbord |
|---|---|---|
| Giration 35° : avance / diamètre tactique | 42 m (2,81 Lpp) / 28 m (1,87 Lpp) | 42 m (2,83 Lpp) / 29 m (1,91 Lpp) |
| Giration 35° : 90° / 180° | 12 s / 19 s | 11 s / 18 s |
| Zig-zag 10/10 : 1er / 2e dépassement | 8,3° / 15,3° | 11,0° / 10,5° |
| Zig-zag 20/20 : 1er dépassement | 25,8° | 33,1° |
| Arrêt d'urgence (avant toute → arrière toute) | 85 m (5,7 Lpp), 30 s, cap +72° | |
| Arrêt en erre (Stop) | 50 % de la vitesse en 39 s / 132 m ; 25 % en 1 min 57 s / 265 m | |
| Vitesses établies | 2,96 / 4,98 / 6,96 / 9,49 nœuds (2 / 9 / 29 / 190 kW) | |
| Marche arrière établie | −6,7 nœuds, le navire tourne en rond (+150°/min barre à zéro) | |

Repères : chalutier de 85 m de Kim et Lee aux essais en mer (avance 2,5 à 2,8 L, diamètre 2,6 à 2,9 L, zig-zag 10/10
18°). Feux d'un navire de moins de 50 m (un feu de mât, feux de côté, poupe, un feu de mouillage, colonne rouge-blanc-
rouge ; portées de la règle 22 c) et feux de pêche en fin de liste (`[identite] peche = "chalut"` : vert sur blanc,
règle 26 b) ; les listes des trois autres navires sont inchangées à l'octet près. Tableau des feux de la cabine :
groupe « PÊCHE » et combinaison « Pêche » (règle 26, deux cônes pointes réunies) à la place de « Tirant d'eau ». AIS :
type 30 (`[ais] type_navire`). Modèle 3D généré (gabarit `peche_chalutier` : coque en V à étrave inversée, pont de
travail, shelter, timonerie, mât, portique, treuils, panneaux de chalut, pavois), cinq livrées, fiche PDF ; limite : le
mobilier des grandes passerelles déborde de sa timonerie (question 189).

## 11. Carte fine du poste instructeur (décision 2 d'ETDEL)

Tous les traits de la carte (`phileas/poste/carte_2d.gd`, `instructeur/pnj/trace_routes.gd`) sont antialiasés, à
largeur fixe à l'écran : `TRAIT_FIN` 1,0 px (quadrillage, isobathes, chenaux, emprise, alignements, sillages, tirets),
`TRAIT` 1,25 px (côte, coques, vecteurs, routes, points), `TRAIT_FORT` 1,5 px (route du PNJ choisi, échelle),
`TRAIT_CHOISI` 1,75 px (≈ 1,95 px à l'écran, cercles de l'élément choisi). Mesuré dans le rendu Compatibility : sous
1 px, l'antialiasage ne joue plus ; le MSAA 2D n'y existe pas (aplats bordés d'un trait fin). Captures avant/après :
`captures/0.18.0/instructeur_*_avant.png` et `instructeur_*.png` (tracé, routes, de près, de loin).

## 12. Configurateur : écrans debout ou à plat (décision 3 d'ETDEL)

Champ de place `pose` (« debout » par défaut, « plat ») au protocole, dans la disposition en vigueur, les
configurations enregistrées et leurs archives ; un écran à plat est dessiné sur le plan comme sa surface vue de dessus.
**Un écran de vue reste debout** : la disposition qui en pose un à plat est refusée par le serveur et le configurateur
l'empêche (une vue extérieure se regarde devant soi, comme par les fenêtres ; sur un écran couché, l'horizon serait vu
en biais rasant). Exemple du matériel d'ETDEL : la tablette à plat. Capture `configurateur_ecran_a_plat.png`.

## Références

### Documents utilisés
- Nomoto K., Taguchi T., Honda K., Hirano S. (1957). *On the steering qualities of ships*. International Shipbuilding
  Progress 4 (35) : modèle du premier ordre, r′ = K′·δ en giration établie.
- Fossen T. I. (2011). *Handbook of Marine Craft Hydrodynamics and Motion Control*. Wiley, § 7.2 (modèles de Nomoto,
  ordres de grandeur de K′) et ch. 2 (cinématique).
- OMI — Résolution MSC.137(76) (2002), *Standards for ship manoeuvrability* (diamètre tactique ≤ 5·L).
- OMI — SOLAS, chapitre II-1, règle 29 (appareil à gouverner : 35° d'un bord).
- OMI — *International Code on Intact Stability* (Code IS 2008), partie A, 2.3.4 (période de roulis T = 2·C·B/√GM,
  coefficient de pente effective r du critère météorologique).
- Jensen J. J., Mansour A. E., Olsen A. S. (2004). *Estimation of ship motions using closed-form expressions*. Ocean
  Engineering 31, 61–85 (pilonnement et tangage d'un caisson, effet de Smith) : forme simplifiée, quasi statique.
- OMM — échelle de Beaufort (v = 0,836·B^1,5 ; hauteur probable des vagues en haute mer) ; DNV-RP-C205, § 3.5.5
  (période de pic) ; `phileas/poste/vue3d/etat_mer.gd` (mer du vent de la vue 3D, mêmes relations).
- OMI — RIPAM/COLREG 1972, règles 20, 23, 27 et 30, annexe I.
- Meeus J. (1998). *Astronomical Algorithms*, 2e éd., Willmann-Bell, ch. 15 (lever et coucher : −0°50′).
- Dubins L. E. (1957). *On curves of minimal length with a constraint on average curvature, and with prescribed
  initial and terminal positions and tangents*. American Journal of Mathematics 79 (3) (trajectoires arc puis droite).
- Khronos Group (2021). *glTF 2.0 Specification* ; ISO/PAS 17506:2012 (COLLADA 1.5) ; CEI 61966-2-1 (sRGB).
- Rossignac J., Borrel P. (1993), *Multi-resolution 3D approximations for rendering complex scenes* ; Garland M.,
  Heckbert P. (1997), *Surface simplification using quadric error metrics* ; Lindstrom P. (2000), *Out-of-core
  simplification of large polygonal models*.
- `docs/recherches/ressources_libres.md` § 0, 3, 10, 12, 13, 14 ; `docs/recherches/j8_navires_3d.md` § 4 ;
  `docs/recherches/j9a_pilote.md`.
- Échelle de Beaufort (force 7 : 28 à 33 nœuds).

- Baird Maritime, Vessel Reviews *Mere du Christ II* (2024), *Télémaque* (2019), *Yaka II* ; Piriou (2019), chalutier
  coquillier de 16 m *Télémaque* ; Kim S.-H., Lee C.-K. (2021), J. Mar. Sci. Eng. 9:854 (formules de Kijima et al. 1990) ;
  Holtrop J., Mennen G. G. J. (1982) ; RIPAM règles 22 c, 26, annexes I et III (navire de pêche).

### Documents utiles
- Fossen T. I. (2011), § 10.3.2 (guidage par ligne de visée) ; Lekkas A. M., Fossen T. I. (2014), *Integral LOS path
  following for curved paths* ; Børhaug E. et al. (2008), *Integral LOS control* : pilote de route physique de la
  première version de J10 (retiré), à reprendre pour un PNJ physique si ETDEL le demande un jour.
- Manuels de pilotes « track control » (Kongsberg, Anschütz) : rayon, point de mise de la barre (« wheel-over »).
- Lewandowski E. M. (2004). *The Dynamics of Marine Craft : Maneuvering and Seakeeping*. World Scientific
  (mouvements sur houle, pour J13).
- Godot 4.7 — documentation : GLTFDocument, PCKPacker, ProjectSettings.load_resource_pack, Visibility ranges.
