# Étude de sources : références de marée (lecture de pages seulement, 23/11/2026)
Légende : [lu] vérifié sur la page ; [?] non vérifié, à contrôler avant usage.

## Q1. Référence pour la côte anglaise
| Source | Licence | Sans compte | Format | Contenu | URL |
|---|---|---|---|---|---|
| EA tide gauge API (44 marégraphes UK) | OGL v3 [lu] | oui [lu] | JSON/CSV, 15 min, UTC ; réf. locale et mAOD | mesures, ~4 semaines glissantes ; archives CSV quotidiennes sous `/archive` | environment.data.gov.uk/flood-monitoring/doc/tidegauge |
| BODC UK National Tide Gauge Network (Dover, Newhaven, Portsmouth, Weymouth, Devonport, Jersey, Bournemouth…) | non lue (page Copyright) [?] | non : inscription BODC requise [lu] | NTSLF/ESLD/WOCE (texte) [lu] | mesures traitées, fichiers annuels et mensuels depuis 1915 | bodc.ac.uk/data/hosted_data_systems/sea_level/uk_tide_gauge_network/processed/ |
| Constantes harmoniques UK | non trouvées en ouvert | - | - | ni BODC ni EA ne les annoncent [lu] | - |
| Admiralty EasyTide / TotalTide | non ouvert (propriétaire, UKHO) [?] | - | - | prédictions, interdit de les réutiliser | - |
| Channel Coastal Observatory | non étudié | - | - | surtout houle et trait de côte, pas de marée de référence | - |

Moyen de vérifier : PM/BM mesurées sur 1 à 2 mois (EA, 15 min) ; l'heure de PM et le marnage se lisent aux jours de coefficient connu (le coefficient SHOM date la marée ; vives-eaux = coef. > 70). Hauteurs sont en mAOD ou en zéro de carte local selon la station ; Newlyn n'est pas le niveau moyen de la Manche.

## Q2. Marée par la date
| Source | Licence | Inscription | Remarque |
|---|---|---|---|
| FES2022 (hauteurs) | « tous usages » selon licence Aviso [lu] | oui, AVISO+ (gratuit, motif demandé) [lu] | courants non distribués ; citation obligatoire ; FES2014 idem [lu] |
| EOT20 (17 ondes, 1/8°) | CC BY 4.0 [lu] | non apparente [lu] | NetCDF, ~2 Go, SEANOE DOI 10.17882/79489 ; 66°S-66°N |
| GOT4.10 / GOT5.5 | non trouvée [?] | non indiquée par pyTMD [lu] | NASA GSFC, `fetch_gsfc_got()` |
| TPXO | droits Oregon State, accord à accepter [?] ; usage non commercial probable [?] | oui, demande aux auteurs [lu] | exclu par prudence |
| SHOM RAM (Références Altimétriques Maritimes) | Licence Ouverte 2.0 [lu] | à vérifier (403 à la lecture) | contient des constantes harmoniques par site [lu] ; Brest et Le Havre non confirmés |
| SHOM REFMAR (mesures) | licence ouverte [lu] | à vérifier | DOI 10.17183/REFMAR#RONIM |
| Prédictions SHOM (annuaires, 1000 ports) | non ouvertes en général [?] | - | ne pas réutiliser sans accord |
| pyTMD | MIT (doc CC BY 4.0) [lu] | - | prédit hauteur à un point/date depuis FES, EOT, GOT, TPXO ; `compute.tide_elevations()` |
| utide | MIT [?] | - | analyse/synthèse harmonique si on dispose de séries ou constantes |

Coefficient (source : SHOM, via Wikipédia « Coefficient de marée » et formation REFMAR) : C = 100 × demi-marnage semi-diurne / U, calculé à Brest seul, sur les seules composantes semi-diurnes ; U = 6,10 m en marnage, soit 3,05 m en demi-marnage, vives-eaux d'équinoxe. Equivalent : C = (PM - BM)/U × 100, U = 6,10 m [lu]. Le texte officiel du SHOM (Annuaire des marées) n'a pas pu être lu : à recouper. Oui, il se calcule des constantes de Brest : synthèse de M2, S2, N2, K2, Nu2, Mu2, L2, T2, 2N2 sur la date, puis PM-BM semi-diurne (composantes exactes à confirmer dans la formation).

## Recommandation
- Q1 : API EA (OGL, sans compte, ~quelques Mo) pour Dover, Newhaven, Portsmouth, Weymouth, Devonport, 4 à 8 semaines de données à 15 min ; faire un script de requête. BODC ensuite si besoin de longues séries (compte à créer par ETDEL).
- Q2 : EOT20 (CC BY, sans compte, 2 Go) + pyTMD (MIT) : on prédit, par date, la marée à Brest et au Havre ; coefficient par la formule ci-dessus, avec les seules ondes semi-diurnes à Brest. Alternative plus petite : constantes de Brest/Le Havre du SHOM RAM si leur accès est confirmé. FES2022 plus précis en Manche mais inscription AVISO (à ETDEL).
- Contrôle croisé : coefficients publiés de maree.info (prédictions SHOM) sur quelques jours, hors réutilisation.

## Références (URL lues)
- https://environment.data.gov.uk/flood-monitoring/doc/tidegauge
- https://www.bodc.ac.uk/data/hosted_data_systems/sea_level/uk_tide_gauge_network/ et .../processed/
- https://pytmd.readthedocs.io/en/latest/ , .../project/Licenses.html , .../getting_started/Getting-Started.html
- https://www.aviso.altimetry.fr/en/data/products/auxiliary-products/global-tide-fes.html
- https://www.seanoe.org/data/00683/79489/
- https://fr.wikipedia.org/wiki/Coefficient_de_marée
- https://services.data.shom.fr/geonetwork/1/api/records/MAREE_COURANTS_RAM.xml (403, repris des résultats de recherche)
- https://refmar.shom.fr/sites/default/files/2024-07/Formation-Niveau-Mer-Vincent-Donato9a0d.pdf (trop gros, extrait de recherche)
- https://data.shom.fr/donnees/refmar (page sans contenu lisible)
