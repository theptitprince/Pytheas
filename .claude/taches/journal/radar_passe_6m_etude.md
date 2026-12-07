# Passe du port de plaisance du Havre à 6 M : étude (agent capteurs, 25/11/2026)
Étude seule, rien codé. Mesures hors boucle sur la copie `radar_latence` (`grille.construire_grille`, `echos.snr_rayons`, `_pentes`), monde `Pytheas\monde\manche`, marée fixe 4,50 m, antenne E-Flexer 31,6 m (silhouette 14 + 12,6 + 5 m), grilles de 5 et 20 m calées sur le réseau des fenêtres (emprise multiple de 20 m). Scripts : scratchpad `passe\` (`carte.py`, `masque.py`, `detail.py`).
## Résolution
- **Gisement** : 0,95° (XN24AF) à 4,1 M (7 593 m) = 126 m ; rayon vidéo 1/2048 de tour = 23 m. Lobe aller-retour gaussien du code : écart-type 0,285°.
- **Distance** : cτ/2 = 10,5 m (0,07 µs), 75 m (0,5), 105 m (0,7) ; case vidéo à 6 M = 10,85 m. **À 6 M, la cabine n'a que 0,5 µs (MP) ou 0,7 µs (LP)** : SP jusqu'à 3 NM (BridgeMaster E, UG 3.6) ; table `IMPULSIONS` de `Phileas\poste\radar\ecran_radar.gd`. Le 0,07 µs de la preuve 5 n'existe pas sur l'appareil à cette échelle.
- **Géométrie** (relief de 5 m) : digue proche N–S (face à la rade, crête 5,44 m) ; digue lointaine au 108° (musoir n 471 815, e 603 305 ; crête 4,84 m). La passe de 90 m est presque dans l'axe de visée (080°) : elle ne pourrait sortir qu'en vide **en distance**, d'environ 140 à 190 m entre la face proche et la crête lointaine sur les rayons 080,1 à 080,9°.
## Mesures
- **Masquage (décisif)** :
  - Critère : la crête lointaine n'est vue que si h_lointaine ≥ h_proche − 0,44 m (pente de visée −3,93 mrad depuis la crête proche, plus 0,15 m de courbure sur 170 m). Ici 4,84 < 5,00 m : **elle est dans l'ombre**.
  - Rayon par rayon, à 5 m : là où la case lit la crête proche (5,44 m), la crête lointaine ne dépasse que de 0,03 m (rayon 080,33°).
  - Elle ne « sort » (de 2,87 m) que sur le rayon 080,16°. Là, les centres de case espacés de 10,85 m sautent la crête proche, large d'environ 5 m (lue à 2,45 m).
  - L'écho lointain du 5 m (7 à 11 dB sans bruit en 0,5 µs ; seuil d'affichage 7,2 dB, 99,5 % du bruit) est donc une fuite d'échantillonnage, pas une vue réelle. À 20 m, aucune crête lointaine n'est vue.
- **Impulsions de la cabine, 5 m** :
  - 0,7 µs : creux entre les deux échos de 2,8 à 15 dB, au-dessus du seuil sur 080,0 à 080,3° : comblé.
  - 0,5 µs : crête proche 17 à 19 dB ; le vide n'apparaît que devant la fuite.
- **Vue de face, sans masquage, à 4,1 M (calcul)** :
  - Demi-passe de 0,34°, soit 1,19 écart-type : creux au milieu de 2Q(1,19) = −6,3 dB seulement sous un mur continu, donc pas de vide.
  - La passe s'ouvre (creux sous le seuil) en deçà de 2,97 M avec 10 dB de marge, et en deçà de 1,9 M avec 20 dB.
- **Contrôle positif** (code) : antenne dans l'avant-port (n 471 300, e 603 260), vue de face à 517 m, échelle 0,5 M. Vide franc à 5 m comme à 20 m, en 0,07 et 0,5 µs : ±3,0° à 5 m ; −2,6 à +5,0° à 20 m, la tête lointaine étant lue environ 18 m trop court.
- **Fenêtre de 5 m** : une fois recentrée sur cette antenne, elle couvre la passe (centre e 596 300, bord e 605 200 ; passe à 603 305). En régime, la cabine lit donc le 5 m à cet endroit ; le 20 m n'y sert qu'avant la reconstruction, comme dans la preuve 5.
## Verdict
**Conforme : un vrai radar ne la montrerait pas non plus.** À 6 M depuis la rade :
- la digue lointaine est dans l'ombre radar de la proche (rasance de 4 mrad) ;
- l'impulsion de l'échelle (75 à 105 m) comble ce qui reste ;
- vue de face, le faisceau de 126 m comble un vide de 90 m jusqu'à 2 à 3 M.

Aucune correction n'est proposée.

Note proposée au § 6.3, non écrite : « Passe du port de plaisance du Havre vue de la rade à 6 M : non montrée, comme sur un vrai radar. La digue au 108° est dans l'ombre radar de la digue N–S, et vue de face un vide de 90 m ne s'ouvre qu'en deçà de 2 à 3 M (faisceau de 0,95°) ; contrôle : ouvert à 0,3 M. »

Non traité :
- la digue proche en pointillé à 20 m (limite déjà au § 6.3) ;
- la fuite d'échantillonnage le long du rayon (cases de 10,85 m qui sautent une crête de 5 m), même nature, à 5 m.
## Non vérifié
- Noms des digues, tirés du relief et non rapprochés des SLCONS.
- Hauteurs réelles des crêtes. L'ombre tient à 0,16 m près ; elle varie d'environ 0,2 m par 10 m de hauteur d'antenne (31,6 m ESTIME).
- Superstructures absentes du relief : la balise LHV-BCNLAT-0009, au musoir lointain, peut donner un point, pas une passe ; elle a été retirée des mesures.
- Aucune vue de face à 4,1 M n'a été cherchée hors de l'avant-port.
- Pas de vidéo bruitée, de marée du monde, de boucle réelle ni de Phileas.
- Normes citées de mémoire, discordantes : MSC.192(79), 40 m et 2,5° aux petites échelles (§ 5.3.2 à 0,75 M d'après `radar_pas_grille_etude.md`, § 5.4 à 1,5 M de mémoire) ; CEI 62388 non relue.
## Références
Utilisés : `CLAUDE.md` ; `docs/20_instruments.md` § 6.3 ; `docs/recherches/radar_bridgemaster_e.md` (UG 3.6) ; journaux `radar_fenetre_fine.md` (preuve 5) et `radar_pas_grille_etude.md` ; `radar/antenne.py`, `echos.py`, `grille.py`, `processus.py` ; `Phileas\poste\radar\ecran_radar.gd` ; `navires\ferry_eflexer\navire.toml` ; Skolnik, *Introduction to Radar Systems*, 3e éd., 2001 (c·τ/2, faisceau gaussien). Utiles : OMI MSC.192(79) ; CEI 62388.
