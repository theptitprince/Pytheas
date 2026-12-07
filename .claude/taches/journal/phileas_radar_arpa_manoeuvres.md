<!-- ETDEL © 2026 — rapport : essais de l'ARPA de Phileas Radar en manœuvre, cibles, navire porteur, les deux (J20, 0.39.0) -->
# ARPA en manœuvre — rapport d'essais

Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas` (branche `chantier/radar`, sur 43e8e65). Rien de commité.
- **Seul changement dans `poste/radar/arpa.gd`** : une clé d'essai, deux lignes. Avec `journal_arpa=1`, chaque déclenchement de la mémoire courte écrit `ARPA manoeuvre;heure;numéro;mémoire;résidu`. Aucune erreur de code trouvée, donc rien de corrigé.
- **Trois scénarios neufs** dans le chantier `radar` : `pytheas\banc_essais\scenarios\essai_radar_manoeuvre_{cibles,porteur,deux}.toml`.
- **Outils d'essai** (générateur, client de contrôle, analyse, rejeu hors ligne) : dans le dossier temporaire, hors dépôt.

## Essais faits
**Conditions communes** :
- serveur du chantier `radar` avec `--radar ferry_eflexer`, zone d'essai, mer calme ;
- ports libres attribués par le système, vidéo sur 47851 à 47855 ;
- Phileas Radar à `--position -6000,-6000`, échelle 6 NM, N UP, vecteurs T ;
- acquisition par clics simulés à 20 s ;
- vérité lue du flux `etat` par le client de contrôle, pour juger seulement ;
- ordres du navire propre envoyés par le même client (fenêtre `conning`), à heure fixe, et journalisés (`ORDRE;heure;…`).

**Lancements** : 7 réels, plus 3 courts de mise au point.
- 0 SCRIPT ERROR ; import Godot sans erreur ;
- 0 datagramme vidéo écarté ;
- 140 à 190 images par seconde.

| Essai | Navire propre | Cibles |
|---|---|---|
| `cibles` (900 s) | 000 à 12 nd, route droite | à 240 s : collision puis 30° sur tribord (roulier, 10 nd) ; 90° sur bâbord (ferry, 10 nd) ; giration complète sur tribord, R 300 m (12 nd) ; vitesse 12 → 4 → 12 nd |
| `giration_nav2` (1 150 s) | barre 35° à 240 s ; barre 0 après 330° (682 s) | pétrolier stoppé (marque fixe), croiseur 250/10 nd, rattrapé 000/6 nd |
| `pilote60` (800 s) | +60° au pilote à 240 s | idem |
| `stop` (800 s) | levier −1 à 240 s ; 0 à 0,3 nd (322 s) | idem |
| `deux` (840 s) | +60° au pilote à 240 s | X vient de 90° à 240 s ; Y réduit de 14 à 6 nd ; Z, croisement venant de tribord en route de collision, vient de 40° sur tribord à 298 s |
| `giration_logw` (1 150 s) | giration barre 35°, mode LOG-W | idem |
| `giration_ccrp` (1 150 s) | giration barre 35°, NAV, **variante temporaire d'`arpa.gd`** avec compensation de l'antenne (défaut 1), retirée ensuite | idem |

**Manœuvres réelles du navire propre** (vérité) :
- **Giration** : r au plus 0,81 °/s ; la vitesse tombe de 12 à 6 nd ; 330° en 442 s ; manœuvre finie à 873 s, une fois la vitesse revenue.
- **Pilote** : 60° à 0,49 °/s, fini à 454 s.
- **Stop** : 12 à 0,3 nd en 82 s.

**Bouée « Atterrissage »** (σ = 5 m², hauteur 3,5 m) : invisible sur le PPI à 1,9 NM et jamais relevée (LOST TARGET à 30 s). Le pétrolier stoppé a servi de marque fixe.

## Résultats face au tableau 3 (MSC.192(79) § 5.25.4.7)
Les pistes sont jugées toutes les 2,5 s, une fois le vecteur établi (16 relevés).

**Définitions** :
- **Retour** : temps après la fin de la manœuvre (vérité) jusqu'au premier relevé d'où la piste reste au moins 60 s dans la tolérance.
- **Tolérance 1 min** : route relative 11°, vitesse relative 1,5 nd, CPA 1 NM.
- **Tolérance 3 min** : route relative 3°, vitesse relative 0,8 nd, CPA 0,3 NM, TCPA 0,5 min, route vraie 5°, vitesse vraie 0,5 nd.
- **CPA et route relative non jugés** sous 1,5 nd et 1 nd de vitesse relative.

**Pistes** : aucune perdue, aucune permutée dans aucun essai.

### Cibles qui manœuvrent, navire propre en route droite

| Cible (manœuvre) | Écart max pendant ou après | Mémoire courte déclenchée | Retour 1 min | Retour 3 min |
|---|---|---|---|---|
| Collision, 30° (239–294 s) | route vraie 25°, vitesse relative 3,5 nd, CPA 0,48 NM, TCPA 2,6 min | jamais | 51 s | 81 s |
| 90° (238–366 s) | route vraie 48°, vitesse relative 7,8 nd, CPA 0,78 NM | jamais | 74 s | 126 s |
| Giration 360° (238–549 s) | route vraie 58°, vitesse vraie 4,1 nd | 4 fois : à 62 s du début, puis toutes les 85 s | 56 s | 84 s |
| Vitesse 12 → 4 → 12 nd (239–645 s) | vitesse vraie 4,2 nd (l'ARPA suit avec 40 à 60 s de retard) | jamais | 18 s | 75 s |

- **Vecteur à la fin de la manœuvre** : il a encore 50 à 140 s de retard. Exemple : la cible a fini sa route de 90° à 366 s, l'ARPA ne donne la bonne route qu'à 500 s.
- **Faible vitesse relative** (cible de 90°, environ 2 nd en fin d'essai) : la route relative sort de 3° avec un écart de vitesse de 0,1 nd.

### Navire porteur qui manœuvre, cibles en route droite

**Giration barre 35°, NAV** (246–873 s) :
- **Pétrolier stoppé** : vitesse vraie affichée au plus 1,82 nd (au 122), au-dessus de 0,5 nd pendant 559 s, soit toute la giration.
- **Écarts au plus** : route relative 34° (rattrapé), CPA 1,24 NM (croiseur), vitesse relative 1,8 nd.
- **Part des relevés dans la tolérance pendant la giration** : 8 à 15 % à 3 min ; 57 à 91 % à 1 min.
- **Retour** : immédiat à la fin (sous 2 s), parce que la fin compte aussi le retour de la vitesse.
- **Mémoire courte** : jamais déclenchée, à tort ni à raison.

**Giration, LOG-W** : identique à NAV à 0,05 nd près (1,78 nd, 556 s). Mer calme, sans courant : seul change l'écart de source de la vitesse propre.

**60° au pilote** :
- **Marque fixe** : 1,12 nd au plus, au-dessus de 0,5 nd pendant 175 s ; retour 3 min 64 s après la fin.
- **Croiseur** : retour en 1 s.
- **Rattrapé** : route vraie 8,3° au plus ; retour en 33 s.

**Stop** :
- **Marque fixe** : 0,14 nd au plus. Toutes les pistes restent dans les tolérances.
- **Croiseur** : sort deux fois de la tolérance de vitesse à 3 min, à 0,9 nd, entre 500 et 580 s, longtemps après le stop. Son écho a sauté de 75 à 37 m (voir « Pour l'agent principal »).

### Les deux à la fois (`deux`)
Navire propre +60° (260–454 s).

| Cible | Écart max | Mémoire courte | Retour 1 min / 3 min après 454 s |
|---|---|---|---|
| X, 90° (238–366 s) | route vraie 44°, vitesse vraie 4,6 nd | 1 fois, à 362 s, quand le virage s'achève | 0 s / 53 s |
| Y, 14 → 6 nd (239–425 s) | vitesse vraie 3,6 nd ; route relative 84° quand la vitesse relative s'annule | jamais | 5 s / 70 s |
| Z, rencontre, 40° (298–360 s) | route vraie 31°, vitesse relative 3,9 nd | jamais | 1 s / 90 s |

**Rencontre** : le CPA de Z est resté à 0,47 NM au plus de la vérité, et la piste n'a pas permuté.

## Défauts constatés

### 1. Position de l'antenne non compensée (CCRP)
**Constat** : c'est le défaut principal pendant les girations du navire propre.
- L'ARPA rapporte le relevé, mesuré depuis l'antenne (x = 76 m sur l'E-Flexer, `antenne.py`), à l'estime du point de référence tirée du GPS (antenne GPS au point de référence, `mesures.py`).
- En giration, l'antenne décrit un cercle de 76 m de rayon autour de ce point. Toute cible prend donc une fausse vitesse r × 76 m :
  - 2,1 nd à 0,8 °/s (1,8 nd mesurés après lissage) ;
  - 1,3 nd à 0,49 °/s (1,1 nd mesurés).

**Correction proposée** : compenser l'écart de l'antenne au point de référence, comme l'exige MSC.192(79) § 5.9.1 (« facilities should be provided to compensate for the offset between antenna position and the consistent common reference point »). C'est l'ajout de R(cap) · (x, y)ₐₙₜₑₙₙₑ au relevé et au clic d'acquisition.

**Essayée en lancement réel** (variante temporaire, x = 76 m posé en dur, retirée ensuite), sur la même giration :

| Mesure | Sans compensation | Avec compensation |
|---|---|---|
| Fausse vitesse de la marque fixe | 1,82 nd, au-dessus de 0,5 nd pendant 559 s | 0,57 nd, au-dessus de 0,5 nd pendant 25 s |
| Route relative du croiseur | 28° | 2,8° |
| Route relative du rattrapé | 34° | 2,8° |
| Part dans la tolérance 3 min pendant la giration | 8 à 15 % | 65 à 97 % |

- **Rejeu hors ligne** des relevés de l'essai sans compensation (relevés reconstitués du journal) : il redonne ces chiffres à 0,02 nd près.
- **60° au pilote** : la fausse vitesse de la marque tombe de 1,07 à 0,60 nd.
- **Ce que la correction demande** : la position de l'antenne de chaque émetteur, et celle de l'antenne GPS, doivent parvenir à Phileas. C'est un changement de protocole (message `navires` ou `radar`), donc **à l'agent principal**.

### 2. Détection de manœuvre trop tardive (§ 5.25.4.4 : « detected as early as possible »)
**Constat** :
- Le seuil (deux résidus de plus d'une demi-porte, environ 100 m à 3 NM) n'a jamais été franchi pour les changements de route de 30° et de 90°, ni pour le changement de vitesse.
- Pendant une giration continue, il se déclenche toutes les 85 s : la mémoire repart à 6, puis remonte à 40.
- Les résidus d'une cible en route droite sont minimes : 2 à 5 m au 95ᵉ centile, 2 m en moyenne quadratique, reconstitués du journal. Le seuil vaut donc 20 à 50 fois le bruit.

**Variantes rejouées hors ligne** sur les relevés réels :

| Règle | Retour 3 min : 30° / 90° / 360° / vitesse | Effet sur les cibles qui ne manœuvrent pas |
|---|---|---|
| Actuelle | 86 / 126 / 94 / 78 s | aucun déclenchement à tort |
| Compensation de l'antenne, deux résidus de plus de 30 m, mémoire ramenée à 12 | 21 / 49 / 64 / 8 s | déclenchements à tort sur la marque fixe et le croiseur pendant les girations du navire propre et sur les sauts d'écho ; fausses vitesses de 3 à 5 nd au lieu de 0,6 à 1,2 nd |
| Moyenne de 4 résidus (20 ou 30 m) | semblable | déclenchements à tort aussi |
| Mémoire ramenée à 6 au lieu de 12 | — | dépassements de vitesse de 8 à 10 nd |

**Proposition** :
- **D'abord** la compensation de l'antenne (défaut 1).
- **Ensuite**, un test de manœuvre normalisé par le bruit des relevés, qui résiste aux sauts d'écho isolés : test du χ² sur l'innovation normalisée cumulée sur une fenêtre glissante, ou mémoire évanouissante. Voir Bar-Shalom, Li et Kirubarajan, *Estimation with Applications to Tracking and Navigation*, Wiley 2001, ch. 11, et Brookner 1998.
- **Remise de la mémoire à environ 12** plutôt qu'à 6.
- **À étudier, rien n'est changé** : aucune règle essayée ne gagne partout.

## Pour l'agent principal (hors de mon périmètre)
- **Protocole** : position des antennes radar et GPS pour la compensation (défaut 1).
- **Radar du serveur** :
  - la bouée Atterrissage n'a aucun écho visible à 1,9 NM (bande X, σ = 5 m², 3,5 m) ;
  - les relevés sont presque sans bruit (résidus de 2 m en moyenne quadratique), ce qui flatte la précision de l'ARPA face à un vrai radar ;
  - l'écho d'un navire saute parfois de 30 à 50 m en 20 à 40 s (croiseur à 500–580 s de `stop`, Y à 714 s de `deux`), ce qui donne jusqu'à 0,9 nd de fausse vitesse. Cause non élucidée (lobes du trajet réfléchi ?).
- **Physique, simple constat** :
  - giration de l'E-Flexer, barre 35° à 12 nd : 0,8 °/s, vitesse divisée par deux, 330° en 7 min 22 s ;
  - stop de 12 nd à 0,3 nd en 82 s, levier −1.
  - Non jugés : à faire voir à ETDEL ou à l'agent `validation`.
- **Charge du PC** : environ 60 processus Python d'autres passes tournaient (lancés vers 04 h 30), charge de 68 à 71 % ; je ne les ai pas arrêtés. Jusqu'à 4 essais à la fois. Aucun rayon écarté, et aucune mesure de temps n'est en jeu ici.
- **Arrêts** : tous mes serveurs ont été arrêtés par leur PID, y compris un essai LOG-W de 800 s relancé en 1 150 s.

## Non vérifié
- **Un seul passage par essai** : les centiles portent sur des relevés corrélés.
- **Situations non essayées** : mer formée, courant (LOG-W sans courant ne diffère pas de NAV), autres échelles, autres positions d'antenne.
- **Scénarios de la CEI 62388** : non trouvés en page ouverte. Seule une source secondaire en donne la structure : 5 scénarios, § 11.3.14 de l'éd. 2.0, sans les manœuvres.
- **Variantes de détection** : jugées hors ligne seulement, sur les relevés reconstitués. Le rejeu reproduit les résultats réels : 51/86 s contre 51/81 s, et 74/126 s à l'identique.
- **Captures** : une par essai, à heure d'horloge.

## Questions (avec leur défaut)
1. **Compensation de l'antenne au point de référence** (§ 5.9.1), avec un changement de protocole. Défaut : à faire, par l'agent principal, puis par moi dans `arpa.gd`.
2. **Détection de manœuvre** : défaut, rien ne change avant la compensation, puis étude d'un test χ² sur fenêtre glissante, mémoire ramenée à 12.
3. **Clé `ARPA manoeuvre`** du journal d'essai, gardée dans `arpa.gd`. Défaut : gardée.
4. **Scénarios `essai_radar_manoeuvre_*.toml`**, à garder dans le banc. Défaut : oui, ils sont non suivis dans le chantier `radar`.

## Captures (`D:\CLAUDE_CODE\_SIMU\captures\radar\phileas\`)
- `arpa_manoeuvre_cibles_420s.png` : cibles en manœuvre, alarme CPA de la cible de collision.
- `arpa_manoeuvre_giration_nav_330s.png` : cap 056, pétrolier stoppé à 1,1 nd au 310.
- `arpa_manoeuvre_giration_nav_460s.png`, `arpa_manoeuvre_giration_logw_460s.png`.
- `arpa_manoeuvre_pilote60_300s.png`, `arpa_manoeuvre_stop_330s.png`, `arpa_manoeuvre_deux_360s.png`.

## Références
### Documents utilisés
- Tâche `.claude/taches/phileas_radar_arpa_manoeuvres.md` ; rapports `journal/phileas_radar_arpa.md` et `journal/phileas_radar_arpa_grands_echos.md`.
- OMI, résolution MSC.192(79), 2004, § 5.9.1 (CCRP), § 5.25.4.4 et § 5.25.4.7, tableau 3.
- Sperry Marine, *BridgeMaster E Radar User Guide* 65800010A, ch. 7 (rien de chiffré sur les manœuvres).
- `chantiers\radar\pytheas\commun\PROTOCOLE_RESEAU.md` (`ordres`, `pilote`, `commande`, vidéo radar) ; `pytheas/serveur/trafic/cinematique.py` ; `pytheas/serveur/capteurs/radar/antenne.py` ; `pytheas/serveur/capteurs/mesures.py`.
- Cambridge Pixel, « Testing radar trackers for IMO compliance » (structure des scénarios de la CEI 62388), https://cambridgepixel.com/insights/testing-radar-trackers-for-imo-compliance/

### Documents utiles
- CEI 62388 éd. 2.0, 2013, § 11.3.14 et annexe F (aperçu : https://webstore.ansi.org/preview-pages/IEC/preview_iec62388%7Bed2.0%7Den.pdf).
- Bar-Shalom Y., Li X. R., Kirubarajan T., *Estimation with Applications to Tracking and Navigation*, Wiley, 2001, ch. 11 (cibles qui manœuvrent).
- Brookner E., *Tracking and Kalman Filtering Made Easy*, Wiley, 1998.
