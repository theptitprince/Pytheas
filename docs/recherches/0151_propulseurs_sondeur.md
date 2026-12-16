<!-- ETDEL © 2026 — note de construction 0.15.1 : propulseurs d'étrave au choix et en mode manœuvre seulement, sondeur refait -->
# Propulseurs d'étrave au choix, alimentés en mode manœuvre seulement ; sondeur refait (0.15.1)

Trois demandes d'ETDEL du 29/10/2026, livrées dans la 0.15.1, côté serveur et à l'affichage.

## 1. Propulseurs d'étrave en service, au choix

Demande : « je n'aime pas beaucoup la façon dont c'est réalisé ; on devrait pouvoir choisir lesquels on veut (ils
n'ont pas le même effet vu qu'ils ne sont pas placés au même endroit) ». La règle de J6a reste : l'ordre est **commun**
à tous les propulseurs en service, jamais un propulseur seul.

- **Commande** `propulseurs_choisis` (`COMMANDE_CHOIX_PROPULSEURS`) : entier, masque de bits (bit i : propulseur i de
  `navires[].propulseurs`, ordre de navire.toml), de 0 (aucun) à 2^n − 1 (tous). Une commande neuve, qui ne se confond
  pas avec l'ancien entier. Bornée puis arrondie par le serveur.
- **Ordre commun** : le monde donne aux propulseurs du masque l'ordre commun et ramène les autres à 0. L'ordre commun
  est le premier ordre non nul des propulseurs (après un regroupement, chacun vaut l'ordre commun ou 0 ; un
  `propulseur` du même message les met tous à sa valeur). Quand aucun propulseur n'était en service, il est perdu :
  la cabine envoie donc `propulseur` avec chaque changement de choix.
- **Ancien nombre** `propulseurs_en_service` (J6a) : refusé aux cabines (plus dans la liste des commandes), relu par le
  monde avec la règle de la 0.13.0 au bit près (essai `test_ancien_nombre_en_service_relu_au_bit_pres`) ; le dernier
  reçu des deux l'emporte (`Monde._appliquer`).
- **Publication** : `etat.navires[].choisis` (masque, 12 octets au plus) à la place de `en_service` (lu encore).
- **Affichage** : un bouton lumineux par propulseur sur un petit plan de l'avant du navire, vu du dessus, étrave à
  droite, le plus avancé à droite (éclairé : en service ; sombre : arrêté ; libellé : son numéro, pas de mot d'état),
  au pupitre (onglet Conduite du conning et pupitre de la tout-en-un) et au panneau de commandes de la tout-en-un.
  Plan schématique : les trois propulseurs de l'E-Flexer sont en 8 m (x = 89, 85, 81 m) ; l'ordre est respecté, pas
  les écarts. Touche N : combinaison suivante (masque + 1, en boucle : aucun, 1, 2, 1 et 2, 3, 1 et 3, 2 et 3, tous).

## 2. Propulseurs seulement en mode manœuvre

Observation d'ETDEL : « les propulseurs ne peuvent pas fonctionner si on n'est pas en mode manœuvre (production
d'électricité en mode manœuvre) ».

- **Règle** (navire.toml de l'E-Flexer, `[machine.dynamique] propulseurs_mode_requis = "manoeuvre"`, ESTIME, méthode :
  propulseurs alimentés par les générateurs attelés, qui ne produisent qu'au régime constant du mode manœuvre) : les
  propulseurs n'ont de puissance que si **toutes** les lignes sont dans le mode requis. Hors de ce mode, leur ordre
  effectif est nul : le régime réel redescend avec leur montée habituelle (`temps_montee_s`, 5 s), l'ordre reste
  enregistré (publié tel quel) et reprend son effet au retour en mode manœuvre.
- **Physique** : `propulseurs_lateraux.PropulseursLateraux.alimentes(ctx)`, fonction pure du mode publié par le module
  machine (`ctx["machine"]["lignes"][i]["mode"]`, lui-même tiré des ordres en cours), lue dans `derivees` ; aucun état
  de plus dans `EtatNavire` (le mode est un ordre). Validée par `pytheas.commun.bibliotheque` (seulement dans
  `[machine.dynamique]` d'une machine à modes, avec des `[[propulseurs]]`). Navires sans modes (ferry de 100 m,
  KVLCC2) et machine à régime imposé du banc J1 : inchangés.
- **Protocole** : `navires[].propulseurs_mode_requis` (`"manoeuvre"`, publié seulement s'il y en a un). Le poste en
  déduit, avec `etat.modes`, l'affichage grisé (boutons sombres sans effet, levier grisé) ; aucun octet de plus dans
  l'état.
- **Rejeu au bit près** : une session enregistrée avant la 0.15.1 (version de Pytheas notée dans session.json,
  `rejouer.version_avant`) se rejoue sans la règle (`propulseurs_lateraux.ignorer_mode_requis`), comme la 0.13.2 l'a
  fait pour la remise à zéro à la libération (`monde.remise_a_zero_liberation`). Essai
  `test_rejeu_selon_la_version_de_la_session` : session « ancienne » (règle levée) rejouée identique avec la version
  0.15.0, en écart avec la 0.15.1 ; session nouvelle identique, en écart avec la version 0.15.0. Limite : une session
  enregistrée en cours de développement de la 0.15.1, avant cette règle, porte déjà la version 0.15.1 (le rejeu
  signale l'empreinte du code changée).
- **Banc et fiches** : l'évitage aux propulseurs de l'E-Flexer (E4-9, fiche) se fait au mode par défaut de sa machine,
  le mode manœuvre : résultats identiques au bit près avec et sans la règle (65,29 °/min, 90° en 99,9 s, 180° en
  180,9 s ; hélices opposées : 61,90 °/min). Aucun coefficient retouché. La fiche dit « Alimentation : en mode
  manœuvre seulement (générateurs attelés) ; sans puissance en mode combiné » et l'évitage est marqué « (mode
  manœuvre) ».

## 3. Sondeur refait (« on joue le vrai »)

- **Serveur** : `etat.navires[].sondes` = [avant, arrière], distance de chaque transducteur au fond, au centimètre :
  hauteur d'eau de la zone au transducteur moins le tirant d'eau `d` et le squat de Barrass (le même aux deux,
  ESTIME : enfoncement uniforme, sans assiette ni pilonnement avant J13 ; gîte négligée, transducteurs sur l'axe).
  Transducteurs : `[sondeur] x_avant, x_arriere` des trois navire.toml, ESTIME, ±Lpp/4 sur l'axe, au ras de la quille
  (KVLCC2 ±80 m, ferry de 100 m ±25 m, E-Flexer ±50,625 m) ; à défaut ±Lpp/4 (`bibliotheque.positions_sondeur`).
  `sonde` (hauteur d'eau au milieu) et `squat` ne sont plus publiés (vérités sans instrument), `hsq` reste (alerte
  `echouage`, poste instructeur).
- **Budget de trame** : `sondes` fait 26 octets au plus contre 28 pour `sonde` et `squat` (11 de plus que `sonde`
  seule quand le squat est nul) ; `choisis` 3 de moins que `en_service`. Mesures : E-Flexer en petits fonds, tous feux
  et quatre marques, 1 252 octets au plus (1 260 avant ; budget 1 280) ; E-Flexer en eau profonde 1 233, 1 139 et
  1 121 octets ; ferry de 100 m 813 et 739 (budget 850).
- **Tirants d'eau mesurés** (correction d'ETDEL : « les tirants d'eau sont connus par le bateau lui-même (il y a des
  sondes qui les mesurent) ») : `navires[].tirants` = [avant, arrière], publiés dans le message `navires` (TCP) parce
  qu'ils sont constants pendant un exercice : tirant d'eau `d` de navire.toml aux deux, sans assiette (4DDL) ni
  chargement variable (plus tard : ils passeront dans l'état s'ils varient). Squat non compris (choix) : un capteur
  de tirant d'eau se lit navire stoppé ; en route, la profondeur sous la surface sous-estime donc la profondeur du
  squat, comme à bord. Aucun octet de plus dans l'état.
- **Onglet Sondeur** : AV et AR au décimètre, sous la QUILLE ou sous la SURFACE (deux boutons lumineux) ; sous la
  surface, le sondeur ajoute le tirant d'eau mesuré à l'avant et à l'arrière (TE AV, TE AR affichés, en lecture
  seule ; la saisie à la main de la première version est retirée) ; une mesure négative se lit 0,0 ; un seul SEUIL d'alarme sur la plus petite valeur affichée, bouton ALARME
  (en service ou non), ACQUITTER ; ALIMENTATION : hors tension, écran noir et pas d'alarme. Réglages gardés par navire
  de la bibliothèque (user://sondeur.cfg). Retirés : historique, seconde alarme, squat, tirant d'eau vrai, sonde au
  milieu. Interface d'alarme commune des onglets (`alarme_active`, `alarme_a_acquitter`, `acquitter_alarmes`).

## 4. Onglet Conduite

Rangée de voyants supprimée ; cadran CAP VRAI sans route fond (ligne de foi et cap seulement) ; route fond dans le
bloc des vitesses (valeur du GPS) ; hauteur sous quille et sonde retirées des vitesses ; alarmes de conduite publiées
(alertes, alarmes de la machine, navire figé) par l'interface commune, bouton ACQUITTER sous les vitesses.

## Questions pour ETDEL (questions 121 et 122 de `docs/questions_en_attente.md`)

1. Propulseurs en mode combiné : faut-il **toutes** les lignes en mode manœuvre (choix fait), ou une seule suffit-elle
   (un générateur attelé par ligne, puissance partagée) ? Une ligne en drapeau (débrayée) garde-t-elle son générateur ?
2. Sondeur : portée maximale et précision du sondeur de l'E-Flexer (aujourd'hui : toute profondeur, au décimètre) ;
   position réelle des transducteurs.

## Références

### Documents utilisés
- Demandes et observation d'ETDEL du 29/10/2026 (0.15.1) : propulseurs au choix, propulseurs en mode manœuvre
  seulement, sondeur « on joue le vrai ».
- `pytheas/commun/PROTOCOLE_RESEAU.md` (version 1, 0.15.1) ; `pytheas/serveur/commandes.py`,
  `pytheas/serveur/physique/propulseurs_lateraux.py`, `pytheas/serveur/publication.py`, `pytheas/outils/rejouer.py`.
- `docs/recherches/ferry_cote_d_opale_estime.md` (propulseurs d'étrave, machine à modes de l'E-Flexer) ;
  `docs/recherches/j4_arriere_basse_vitesse.md` (modes combiné et manœuvre) ; `docs/recherches/j5_petits_fonds_squat.md`
  (squat de Barrass).

### Documents utiles
- OMI, résolution MSC.74(69), annexe 4 : normes de fonctionnement des sondeurs (profondeur sous le transducteur,
  alarme de faible profondeur) ; résolution A.224(VII).
- Barrass C. B. (2004). *Ship Squat — A Guide for Masters*.
