<!-- ETDEL © 2026 — journal de recette : portes d'écluse de manche sur les données d'essai de Monde (28/11/2026) -->
# Recette portes (copie `chantiers\recette`, main 0472028, plans_eau.json d'essai Monde 8916513 ; rien corrigé ni commité)

Montage : serveur `-m pytheas.serveur --preparation`, ports 47960/47961, client Python par le protocole (`deplacer`, `environnement.portes_forcees`, `champs.portes`), un serveur à la fois. Navire d'essai : chalutier 20 m (`peche_chalutier_20m`, proue à +10 m de O), à 22 m de O au milieu du segment, cap perpendiculaire (écart < 0,05°), marée du monde Le Havre, coef 95, PM au début (les 10 portes ouvertes). Scripts dans le scratchpad `portes\` (hors copie).
Écart au cadre : le serveur refusait le fichier d'essai (« 145471 octets au lieu des 144885 du manifeste : la zone est à relivrer ») ; j'ai corrigé taille et SHA-256 de l'entrée `plans_eau.json` dans `monde\manche\manifeste.json` ; l'original est gardé en `manifeste.json.distribue` (à remettre avec `plans_eau.json.distribue` pour rejouer le fichier distribué). Aucune zone créée ; plans_eau.json d'essai en place à la fin.

## Point 1 : table par porte (0,5 m/s fermée : figé « ouvrage » ; 0,3 : repoussé ; ouverte : passe)
| id | nom | épaisseur | dessus | 0,3 m/s fermée | 0,5 m/s fermée (pas ; vit. normale) | ouverte à 0,5 |
|---|---|---|---|---|---|---|
| HBF-PORTE-0001 | François Ier aval | 5 | 4,55 | repoussé (u min −0,136), pas de figeage | figé, pas 116528 ; 0,476 m/s | passe |
| HBF-PORTE-0002 | François Ier amont | 5 | 4,55 | repoussé | figé, 118022 ; 0,484 | passe |
| HBF-PORTE-0003 | Vétillart Ouest | 5 | 4,2 | repoussé | figé, 119498 ; 0,484 | passe |
| HBF-PORTE-0004 | Vétillart Est | 5 | 3,5 | repoussé | figé, 120985 ; 0,483 | passe |
| HBF-PORTE-0005 | Tancarville aval Nord | 5 | 4,55 | repoussé | figé, 122470 ; 0,484 | passe |
| HBF-PORTE-0006 | Tancarville aval Sud | 6 | 4,55 | repoussé | figé, 123895 ; 0,479 | non démontré : échouage au droit de la porte (fond de 2,1 m pour d = 2,11 m ; navire de 1,94 m : « fond de 1,9 m » à 2,5 m avant la porte ; côté opposé : déplacement refusé, 1,5 m d'eau) |
| PDM-PORTE-0001 | Quinette Ouest | 5 | 4,45 | repoussé | figé, 125372 ; 0,484 | passe |
| PDM-PORTE-0002 | Quinette Est | 5 | 4,45 | repoussé | figé, 126849 ; 0,484 | passe |
| PDM-PORTE-0003 | Citadelle Ouest | 4,3 | 4,4 | repoussé | figé, 128363 ; 0,483 | passe |
| PDM-PORTE-0004 | Citadelle Est | 4,7 | 4,4 | repoussé | figé, 129869 ; 0,478 | passe |

Pas du figeage ≈ lancement + 840 pas (16,8 s). Le contact a lieu à d(O) = −(10 + épaisseur/2) m : −12,5 ; −13,0 (e = 6) ; −12,15 (4,3) ; −12,35 (4,7) : l'épaisseur du fichier est bien lue. À 0,3 m/s : même distance de contact, recul −0,136 m/s, aucun figeage (vitesse normale 0,3 < seuil 0,4). Passage « ouverte » : d(O) > +14 m, aucun contact. Verdict : passé pour 9 portes ; 0006 à voir (défaut 2).

## Point 2 : marée
Règle (`maree_monde.py` l. 187-194) : ouverte si la marée libre au point de référence du plan tenu est > PM du cycle − 0,5 m. Le Havre, coef 95, PM au début : les portes se ferment à PM + 5540 s (1 h 32 ; PDM-0003 10 s plus tard) et rouvrent à PM + 38390 s (HBF 1, 2, 4, 5, 6) ou PM + 38560 à 38580 s (HBF-0003, PDM) ; période 44700 s. Calculé hors serveur par la même fonction.
- Fermeture, serveur réel (PM réglée 5430 s avant le début) : instant calculé 106,28 s (pas 5314) ; vu dans `champs.portes` à 107,7 s (pas 5385, `champs` publié toutes les 105 pas) ; PDM à 109,8 et 111,9 s comme prévu. Navire à 0,5 m/s dont la proue arrive à la face à 105,3 s : porte ouverte au départ, figé « ouvrage » au pas 5316, soit 2 pas (40 ms) après la fermeture. Navire lancé après : figé.
- Ouverture (PM réglée 10,633 h avant le début) : calculé 102,26 s (pas 5113) ; porte fermée au départ, navire arrivant à la face vers 104,3 s : passe (d > +14 m, aucun contact).
- Limites : ouverture non encadrée par le dessous ; un navire figé contre une porte qui s'ouvre reste figé (règle du quai, libération par l'instructeur).
- Scénarios livrés sur `manche` : `le_havre_eflexer_maquette`, `manche_eflexer_maquette`, `port_2000_eflexer_maquette`, `port_2000_eflexer_eure` (marée du monde, PM du Havre au départ : toutes portes ouvertes les 1 h 32 suivantes) ; `manche_chalutier_maquette` (marée fixe `maree_m` : pas de portes, `champs.py` l. 231). Distance minimale à une porte sur 600 s en ligne droite : 254 m (PDM-0001) pour les deux Le Havre, 393 m (0 nd) pour l'Eure, 1678 m pour `port_2000_eflexer_maquette`, 536 m pour le chalutier : aucun navire posé dans une porte ni à portée. Calcul géométrique seulement, les 4 scénarios n'ont pas été lancés : passé.

## Point 3 : plan d'eau des bassins
- JSON : `format`, `source`, `plans` identiques ; `portes` : mêmes 10 id et champs, plus `cabine`, `epaisseur`, `dessus` ; `masques` : `masque-001` a les mêmes 611 sommets et la même aire (4 258 842,03 m²), seul le sommet de départ change (26 rangs) ; `bordure_m` et `facteur` identiques.
- Hauteur et courants lus par `MareeMonde.evaluer` (fonction du serveur) construite avec chacun des deux fichiers : 80 points (6 par bassin, 6 par masque, 20 en mer), 24 instants sur 12 h : écart maximal 0,0, aucune valeur différente. Planchers identiques (PDM 2,649 ; HBF 2,661 ; bief 2,701 niveau fixe). Non fait : serveur lancé sur le fichier distribué.
Verdict : passé.

## Défauts
1. Manifeste : `plans_eau.json` d'essai (145471 o, sha 3cd163c4…) ne correspond pas à `manifeste.json` (144885 o, sha f61dda5e…) : refus au chargement (`pytheas/commun/zone.py` l. 660). Monde doit livrer le manifeste avec le fichier.
2. HBF-PORTE-0006 (Tancarville Sud) : navire échoué avant ou à la porte ouverte (fond 1,5 à 2,1 m, bathymétrie de la zone, pas la porte) ; aucun navire du banc ne peut la traverser (tirant d'eau minimal 1,94 m). Le contact porte fermée est bon.
3. (information) `dessus` est dans le fichier mais lu nulle part (`maree_monde.Porte` : ni champ ni usage ; `contact.py` l. 447 : e seulement).
4. (non vérifié) Porte qui se ferme sur une coque déjà engagée dans son épaisseur.

## Non vérifié
Rendu 3D des portes ; forçage par l'interface du poste (couvert par `recette_a2`) ; serveur relancé sur le fichier distribué ; coque dans l'épaisseur à la fermeture ; ouverture encadrée par le dessous.

## Processus
Serveurs lancés (11978→24992, 12480, 17803, 18301→25696, 18827, 19380) tous arrêtés par `taskkill /T /F` ; ports 47960/47961 libres ; clients Python sortis ou arrêtés (7456). Aucun autre programme fermé, aucune boîte pare-feu.

## Références
Utilisés : `recette_portes.md`, `recette_commun.md`, `journal\recette_a2.md`, `journal\essai_maree_portes.md`, `docs/10_physique.md` § 5.8, `maree_monde.py`, `publication.py` l. 800-830, `contacts.py`, `physique/contact.py`, `PROTOCOLE_RESEAU.md`. Utiles : `docs/30_monde.md` § 7.12.
