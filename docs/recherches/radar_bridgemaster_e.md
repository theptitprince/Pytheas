<!-- ETDEL © 2026 — note de lecture : écran du radar Sperry Marine BridgeMaster E, modèle de Phileas Radar (§ 6.3) -->
# Sperry Marine BridgeMaster E — écran et commandes

Modèle d'aspect de Phileas Radar (ETDEL, 14/11/2026 ; § 6.3). Images d'ETDEL, qui priment :
`docs/references_visuelles/radar_sperry_bridgemaster_e.webp` (appareil), `radar_sperry_bridgemaster_e_ecran.png`,
`radar_sperry_bridgemaster_e_pcbme.jpg` (PCBME, logiciel de formation de Buffalo Computer Graphics, pas Sperry).

**Source** : Sperry *BridgeMaster E Radar User Guide* 65800010A-6, Rev. A (2003), 246 p., lisible en entier ; pages notées
« UG ». Quatre versions : EPA(L), EPA, ATA, ARPA ; Phileas Radar suit l'ARPA. L'imitation de Transas (NAVI-TRAINER 4000) s'en
écarte par endroits (couleurs d'EBL et de VRM, menu SYSTEM) : elle ne sert plus.

## Commande
Curseur à boule et deux touches : clic gauche = choisir ou basculer ; clic droit = liste, pavé numérique ou annuler (UG 2.6–2.11).
Case survolée encadrée de blanc ; option survolée et valeur en réglage en jaune ; aides en jaune (UG 2.8–2.9). Panneau en option :
RANGE UP/DOWN, TM/RM, TRUE/REL VECTORS, CENTRE, ACK ALARM ; molettes GAIN, RAIN, SEA, EBL 1, VRM 1, PANEL (UG 2.7).

## Disposition (PPI rond à gauche)

| Zone | Contenu |
|---|---|
| Haut gauche | RANGE et + − (0,125 à 96 NM, UG 3.7) ; RR, cercles fixes, marche/arrêt, 6 cercles, pas en veille (UG 3.7) ; TX A (X) : émetteur et bande, MASTER/SLAVE (UG 1.4) ; STBY (UG 3.3) ; impulsion SP / MP / LP (SP jusqu'à 3 NM, MP de 0,5 à 24, LP dès 3, UG 3.6) |
| Haut droite | RM(R), RM(T), TM (UG 5.4) ; H UP, N UP, C UP (UG 5.2) ; HDG vert, rouge sur erreur de compas (UG 4.2) ; vitesse STW ou SOG avec sa source MANUAL, PULSE LOG, ECHO REF, NAV, LOG-W, LOG-G (UG 4.5) ; COG en SOG, effacé sous 1 nd |
| Sous le cap | T/R VECTORS 1 à 60 min, orange si leur mode diffère du mouvement (UG 5.5–5.7) ; T/R TRAILS SHORT, LONG, PERM, OFF, RESET (UG 5.8) |
| Droite | Case d'alarme : NO ALARMS vert ; non acquittée rouge clignotant ; acquittée ALARMS rouge fixe ; clic gauche acquitte (UG 13.2) ; EBL 1, VRM 1, EBL 2, VRM 2 |
| Bas droite | Fiche cible TARGET, RANGE, T BRG, CPA, TCPA, CSE/COG, STW/SOG, BCR, BCT, rouge si un capteur est en défaut (UG 7.20) ; zone de données OWN POSITION (source), WAYPOINT ou WIND/DEPTH (UG 3.17) ; aides ; touches AZ, PI, TOOLS, TARGET, SYSTEM, NAV, CENTRE, TRIAL, MAPS, BRILL ; lecture du curseur quand il entre dans le PPI |
| Bas gauche | PM, HL, EVENT, ENH ; GAIN, RAIN, SEA, MAN/AUTO ; TUNE, AFC/MAN ; AIS ON/OFF ; barres de 0 à 100 % derrière les libellés (UG 3.13–3.16, 3.21) |

## Fonctions du minimum (ETDEL, 14/11/2026)
- **Veille et émission** : démarrage toujours en veille ; TRANSMIT ; STBY puis ACCEPT (UG 2.2–2.11, 3.3). Chauffe d'environ
  3 min à la mise en marche (UG 2.3).
- **Échelles, cercles, HL** : ci-dessus ; HL tenu masque la ligne de foi et les synthétiques (UG 3.9).
- **Gain, mer, pluie** : curseur sur le libellé, clic, boule, clic ; mer et pluie seulement en MAN ; gain mémorisé à part en MAN
  et en AUTO ; réglage conseillé sur 12 ou 24 NM avec un léger chatoiement de fond (UG 3.13–3.14).
- **Traînées** (UG 5.8–5.9), durées selon l'échelle :

| Échelle (NM) | 0,125–0,25 | 0,5–0,75 | 1,5–3 | 6 et plus |
|---|---|---|---|---|
| SHORT | 10 s | 15 s | 30 s | 1 min |
| LONG | 30 s | 45 s | 90 s | 3 min |

- **EBL, VRM** : blancs tiretés ; relèvement T ou R ; défauts EBL 5° et 355°, VRM 2,5 et 4,5 NM ; EBL seul = ERBL ; clic tenu
  sur un écho : ERBL 1 sur ce point (UG 6.2–6.7).
- **ARPA** : clic gauche sur l'écho, à partir de 0,5 NM ; vecteur après 16 bons relevés ; clic droit : abandon ; clic sur une
  cible suivie : elle passe dans la fiche ; abandon d'office au-delà de 40 NM ou après 60 tours sans relevé (UG 7.8–7.12, 8.12) ;
  seuils CPA, TCPA, BCR, BCT depuis la fiche (UG 7.21). Symboles d'alarme de cible, rouges clignotants jusqu'à l'acquittement, par
  priorité : LOST REF, BOW CROSS, CPA/TCPA, AZ ENTRY, LOST TARGET (UG 7.11).
- **Présentation** : clic gauche N UP ↔ C UP, H UP par la liste ; en H UP, mouvement relatif seul (UG 5.2–5.5).

## Hors du minimum (pour le tri avec ETDEL)
Zones d'acquisition AZ (UG 7.16), manœuvre d'essai TRIAL (UG 8.13), positions passées, identifiants, TARGET REPAIR, cibles
d'essai (ch. 8), AIS et association radar-AIS (UG 7.13, 8.6), référence écho et dérive (UG 4.7–4.8), décentrage et CENTRE
(UG 3.20), ENH (UG 3.15), TUNE/AFC (UG 3.16), PM, contrôle de performance (UG 3.10), EVENT, marque d'événement de
l'historique (UG 3.12, 9.9), NAV : routes, alarmes de route, historique (ch. 9), MAPS : cartes radar vectorielles sur carte
mémoire (ch. 10), PI : index parallèles (ch. 11), TOOLS : curseur tournant, marques, virage au rayon (ch. 12), alarmes de
matériel (ch. 13), SYSTEM : maintenance (ch. 14), veille de quart WATCH ALARM (UG 13.4).

## Couleurs
- Palettes : DAY, NIGHT 1, NIGHT 2, NIGHT 3 ; clic gauche sur BRILL : NIGHT 1 → 2 → 3, DAY par la liste ; intensité réglée et
  gardée par élément et par palette ; ligne de foi, alarmes de cible et texte d'alarme jamais éteints (UG 3.22–3.23).
- Données vertes, rouges sur défaut ; DRIFT et vecteurs discordants orange ; curseur, EBL, VRM, marques blancs ; AIS triangle
  vert (UG 2.7, 4.2, 4.8, 5.7, 6.2, 7.13).
- **Fond et échos : non sourcés** (vidéo sur 8 niveaux à l'écran, Ship's Manual 65800010B p. 1-12) ; d'après les images
  d'ETDEL : fond noir, échos jaunes. Couleur des échos réglable : non (seule l'intensité se règle).

## Références

### Documents utilisés
- Northrop Grumman Sperry Marine — *BridgeMaster E Radar User Guide*, 65800010A-6, Rev. A, 2003.
  https://www.bmemarine.com/wp-content/uploads/CD65800010A-6_Rev_A_-_User_Manual.pdf
- Northrop Grumman Sperry Marine — *BridgeMaster E Radar Ship's Manual*, 65800010B-4, Rev. A, 2005, ch. 1.
  https://pdfcoffee.com/65800010b-4reva-ships-manual-pdf-free.html
- Images d'ETDEL (14/11/2026), `docs/references_visuelles/radar_sperry_bridgemaster_e*`.

### Documents utiles
- Transas — *NAVI-TRAINER 4000*, ch. 5, *Bridge Master E Radar Operating Instructions* (imitation, écarts avec Sperry).
  https://www.seapa.com/wp-content/uploads/2022/Bridgemaster-E-Operating-Instructions-1.pdf
- Sperry Marine — *VisionMaster FT User Guide* 65900010 et *Ship's Manual* 65900011 (successeur ; échos jaunes dans ses
  palettes).
- IEC 62388 ; IEC 62288 ; OMI SN.1/Circ.243/Rev.2 ; MSC.192(79).
