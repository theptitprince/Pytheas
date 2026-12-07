<!-- ETDEL © 2026 — compte rendu : feux éteints le jour, étude avant de coder -->
# Feux éteints le jour : étude (17/11/2026)

Lecture seule, aucun fichier modifié hors ce compte rendu. Défauts pris sans personne à qui demander : marqués « défaut ».

## 1. Inventaire : ce qui allume un feu aujourd'hui

**Serveur Pytheas (`main`)**
- `pytheas/serveur/feux_navire.py:323` `HAUTEUR_COUCHER = −0,8333°` (Meeus, coucher du bord supérieur, réfraction comprise) et `:326` `VISIBILITE_REDUITE = 2 milles` (ESTIME) ; `:359-371` `feux_pnj` : masque nul « de jour par bonne visibilité », sinon feux du statut. Feux de ponts (`ponts`, statut mouillage `:335` ; statut `a_quai` sur `chantier/instructeur`, `feux_navire.py:345`) : même règle.
- `pytheas/serveur/scenario/exercice.py:483-495` `NuitZone` : `hauteur < HAUTEUR_COUCHER` au centre de la zone, à l'heure d'éclairage ; appelé par `monde.py:841` `est_nuit`, `:854-870` `_feux_pnj` (chaque pas, `monde.py:1178`).
- Soleil publié : `publication.py:269, 282-290, 808, 849` (`message_soleil`), champ de premier niveau `soleil {hauteur, azimut}` (rad, hauteur géométrique, `commun/soleil.py:7-9`), schéma `commun/protocole.py:2003, 2026, 2038`. Visibilité publiée dans l'environnement.

**Phileas (`main`)**
- Balisage : `poste/passerelle_3d.gd:1346-1378` `_animer_feux` : séquence jouée **en permanence** (`Feux.allume` / `Feux.allume_sequence`, `socle/feux.gd:56-73`), seule la visibilité du point change : `Feux.seuil(hauteur du soleil)` (`feux.gd:107-111`, seuil de jour 1 mlx ESTIME à +2°, de nuit 0,2 µlx à −6°, interpolé). De jour un feu de bouée reste donc vu à quelques centaines de mètres. Sources : `decor.feux` du message `zone` (`passerelle_3d.gd:1842-1848`, `Protocole.Feu`, sans attribut jour/nuit, `protocole.py:1236-1249`) et `balisage.json` (`poste/vue3d/decor_balisage.gd:166-167`).
- Navires (trafic et navire joué) : `navires3d/modele_navire_3d.gd:85-123` : feu allumé selon le masque publié (`feu_allume`), même seuil de perception ; projecteurs de ponts si feu `ponts` allumé et `nuit > 0,2` (nuit de +2° à −6°).
- Onglet FEUX de la cabine : `poste/conning/onglet_feux.gd:80, 158-160` `HAUTEUR_JOUR = −0,833°` : sert seulement aux marques hissées par les programmes ; feux du navire joué réglés à la main (état serveur, `discrets["feux"]`).
- Carte de l'instructeur (`poste/carte_2d.gd:1065-1074`) et ECDIS : symbole d'éclat fixe de la carte, jamais un feu « allumé ». Non concernés.
- `chantiers\pyramide_phileas` : même code aux mêmes lignes (`passerelle_3d.gd:1346-1366`, `feux.gd`), la vue des tuiles ne change rien aux feux.

**Contrat du monde (Monde, `chantiers\3D\outils\monde_3d\donnees_moteur.py:30-39`)** : chaque feu porte `sequence` (rythme seul, pas d'heure) et **déjà** `exhibition` (code S-57 EXCLIT : 2 feu de jour, 4 feu de nuit, null : allumé de nuit). Phileas ne le lit pas (aucune occurrence dans les `.gd`) ; c'est le « feu de jour » des points ouverts (`docs/30_monde.md` l. 861).

**Lumières qui ne sont pas des feux de navigation** : lampadaires et feux d'obstacle du décor (`passerelle_3d.gd:1383-1418` `_animer_lampes`, `nuit` de −1° à −7°), fenêtres du décor de zone, des tuiles, des objets et des modèles tiers (`regler_nuit`, même `nuit`), timonerie (`vue3d/timonerie.gd:217`), façades des navires (`modele_navire_3d.gd:86-92`, +2° à −6°). Toutes réglées par Phileas sur le soleil publié, choix de rendu.

## 2. Qui décide
- Trafic : le serveur (masque `feux` publié), il suffit de changer son seuil.
- Balisage : la hauteur du soleil est déjà publiée (`etat.soleil.hauteur`, Phileas `etat.soleil_hauteur`, `protocole.gd:4208-4210`). Comparer une valeur publiée à un seuil est de l'affichage, comme `Feux.seuil` aujourd'hui : **aucun champ de plus n'est nécessaire**, version du protocole inchangée. Seule réserve : deux constantes (Python et GDScript) pour un même seuil, rattachées au même § des consignes. Variante « un seul endroit » : champ facultatif `feux_nuit` (booléen, `null` par défaut) publié à côté de `soleil` ; plus de fichiers (protocole, publication, `protocole.gd`) pour peu de gain.

## 3. Le réel
- **RIPAM r. 20 b** : règles sur les feux observées « from sunset to sunrise » ; **r. 20 c** : feux aussi de jour par visibilité réduite ; **r. 20 d** : marques « by day » (USCG, Navigation Rules 20-31 ; texte au `afcan.org`).
- **Balisage** : l'AISM définit l'interrupteur crépusculaire comme allumant le feu « at or about sunset » et l'éteignant « at or about sunrise » (dictionnaire AISM, *Daylight control*). Guide AISM 1038 éd. 3 (2016), repris par l'AMSA : allumage vers 50 à 100 lx, extinction vers 150 à 200 lx, hystérésis 50 à 100 lx (valeurs relevées par la recherche dans le texte du guide ; le PDF officiel n'a pas pu être lu ici, à recontrôler). Éclairement horizontal par ciel clair (AMS, *Glossary of Meteorology*, « civil twilight ») : ~410 à 585 lx au coucher, ~2 à 3,5 lx à −6°. Les 50-100 lx tombent donc **dans le crépuscule civil**, peu après le coucher, bien avant −6° (hauteur exacte non chiffrée par une source : ne pas l'inventer). Valeurs de Phares et Balises : non trouvées en ligne.
- **Écart** : la demande (« du crépuscule nautique à l'aube nautique ») éteint les feux du trafic et du balisage pendant tout le crépuscule civil, où le RIPAM les exige (coucher → −6°) et où les cellules les ont déjà allumés. Lue à −12°, l'écart couvre aussi tout le crépuscule nautique. Au Havre (49,49° N, modèle `commun/soleil.py`, chaque soir et symétriquement chaque matin) :

| date | coucher → −6° | −6° → −12° | coucher → −12° |
|---|---|---|---|
| 20/03, 22/09 | 32 min | 38 min | 70 min |
| 21/06 | 44 min | 63 min | 107 min |
| 21/12 | 38 min | 41 min | 79 min |

Sa décision prime ; on lui montre seulement l'écart.

## 4. Solution la plus simple
Un seuil, `SOLEIL_ALLUMAGE` (défaut −6°), comparé à la hauteur géométrique publiée :
- **Pytheas, agent `scenarios`** : `feux_navire.py:321-323` : valeur de `HAUTEUR_COUCHER` (renommée `HAUTEUR_ALLUMAGE`, import de `exercice.py:168, 495` suivi) et ses commentaires ; `feux_pnj` inchangé (visibilité gardée). Même fichier que `chantier/instructeur` (statut `a_quai`) : à faire après sa fusion, ou sur sa branche.
- **Phileas, agent `rendu3d`** (périmètre `poste/vue3d/` et passerelle : **orchestrateur du monde**, chantier `pyramide_phileas`, pour éviter le conflit) : `socle/feux.gd` une constante et une fonction `allume_de_jour(exhibition, hauteur)` ; `passerelle_3d.gd:1363-1366` : `allume = allume and (hauteur < SOLEIL_ALLUMAGE or exhibition jour/permanent)` ; `vue3d/decor_balisage.gd:166` : garder `exhibition` du feu. Feux du message `zone` (ancien découpage) : nuit seulement.
- **Navires 3D, agent `interface`/`navires`** : rien (suivent le masque serveur). **Monde** : rien, `exhibition` est déjà au contrat. Décor (fenêtres, lampes) : rien sauf choix 5 e.
- Consignes : `docs/50_postes.md` § 9.3, § 11.2, « À faire » 0.32.0 et question 5 ; `docs/30_monde.md` § 7.8.5 (feux de jour).
- **Essais** : serveur hors écran sur `le_havre`, heure d'éclairage à −3° puis −7° : masque `feux` des PNJ nul puis non nul, visibilité 1 mille de jour : allumés ; rejeu au bit près (`rejouer derniere`) ; vue 3D hors écran (capture `captures\feux_jour`) à midi, −3°, −7° : balisage éteint, éteint, allumé ; un feu `exhibition` 2 vu de jour ; instructeur qui change l'heure : bascule au fondu.

## 5. Choix à poser à ETDEL (questions fermées, défaut en gras)
a. Seuil : soleil sous **−6° (début du crépuscule nautique le soir, fin de l'aube nautique le matin)**, ou −12° (crépuscule nautique entier en plus : +38 à +63 min chaque soir et chaque matin), ou coucher du RIPAM (−0°50′, comme aujourd'hui pour le trafic) ?
b. Allumage du trafic par visibilité réduite (r. 20 c) : **gardé** ? Et pour le balisage (une cellule ne le fait pas) : **non** ?
c. Feux du navire joué, réglés à la main : **non concernés** ?
d. Feux à secteurs, d'alignement et phares : **mêmes règles que les bouées** ? Feux EXCLIT « de jour » ou permanents (S-57 `exhibition`) : **allumés jour et nuit, comme au maître** ?
e. Éclairage des ponts au mouillage et à quai : **même seuil que les feux** ? Feux d'obstacle aériens et lampadaires (pas des feux de navigation) : **hors de la demande** (gardés de −1° à −7°) ?
f. Constante en double (Python et GDScript) : **oui, sans champ au protocole**, ou champ facultatif `feux_nuit` publié par le serveur ?
g. Bascule nette au seuil (**oui**) ou hystérésis comme une cellule (non) ?

## Références
Documents utilisés : `CLAUDE.md` ; `docs/00_cadre.md` ; `docs/90_organisation.md` ; `docs/50_postes.md` § 9.3, § 11.2, § 11.9, À faire 0.32.0, question 5 ; `docs/30_monde.md` § 7.8.5, points ouverts ; code cité ci-dessus ; OMI, RIPAM (COLREG 1972) règle 20, texte USCG https://www.navcen.uscg.gov/sites/default/files/pdf/navRules/Rules20-31.pdf ; AISM, dictionnaire, *Daylight control*, https://www.iala.int/wiki/dictionary/index.php/Daylight_control ; AISM, Guide 1038 éd. 3, *Methods and Ambient Light Levels for the Activation of AtoN Lights* (2016), https://www.iala.int/content/uploads/2017/03/1038-Ed3-Methods-and-Ambient-Light-Levels-for-the-Activation-of-AtoN-lights_December-2016.pdf ; AMSA, *Aid to Navigation Electrical Installation Design Standard* v1.0 (2023) ; AMS, *Glossary of Meteorology*, « civil twilight » ; Meeus J., *Astronomical Algorithms* (1998), ch. 15.
Documents utiles : OHI S-57 éd. 3.1, attribut EXCLIT ; AISM E-200-2 (portée lumineuse) ; Phares et Balises (Cerema), consignes d'exploitation des feux (non consultées) ; MacInnis, Williamson, Nielsen (SAE 1995), éclairement crépusculaire selon la hauteur du soleil.
