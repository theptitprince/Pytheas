<!-- ETDEL © 2026 — recherche R3 : largeur au tableau des rouliers (rien de codé) -->
# R3 — Largeur au tableau des rouliers (30/11/2026)

## Résultat
**Aucune largeur de tableau publiée trouvée** (plan d'ensemble, fiche constructeur, registre) pour aucun navire du catalogue. Seule la largeur hors-tout B est sourcée. Le Deltamarin « stena-estrid.pdf » contient 4 images (2560 × 1510 px) mais la page n'expose pas de vue de poupe lisible : photo non mesurée, « non trouvé ».

## Tableau
Demi-largeur au tableau « Modèle » = mesure du modèle 3D généré/reçu (ESTIME, pas une source indépendante). « Contour » = 0,30·B actuel du serveur.

| navire | B fiche (m) | B publié (m) | demi-tableau publié | demi-tableau modèle 3D | contour serveur |
|---|---|---|---|---|---|
| ferry_eflexer | 27,8 | 27,8 (Deltamarin ; Stena RoRo ; 28,43 hors tout NIF) | non trouvé | 12,93 (`journal\contour_contact_eflexer.md`, ESTIME) | 8,34 |
| ferry_cote_d_opale | 25,55 (modèle Knossos) | 27,8 (DFDS, même classe) | non trouvé | non mesuré | 7,67 |
| ferry_barfleur | 22,63 | 23,3 (Deltamarin ; Wikipédia) | non trouvé | non mesuré | 6,79 |
| ferry_pride_of_kent | 28,88 | 28,3 (Wikipédia) | non trouvé | non mesuré | 8,66 |
| roulier_coraggio | 26,6 | 26,6 (naviecapitani.it, cité dans la fiche ; non retrouvé par recherche web) | non trouvé | non mesuré | 7,98 |
| transporteur_voitures_k | 37,9 (modèle) | non trouvé (Aegean Highway/K Line : B non relevé) | non trouvé | non mesuré | 11,37 |
| ferry_hiroshima | 18,0 | 18,0 (étude, navire non exploité) | sans objet | — | 5,40 |

Écarts de B à noter : Côte d'Opale fiche 25,55 contre 27,8 réel (−2,25 m, modèle Knossos Palace) ; Barfleur 22,63 contre 23,3 ; Pride of Kent 28,88 contre 28,3. La physique de Côte d'Opale a donc une carène plus étroite que la classe réelle.

## ESTIME proposée (méthode)
- Rapport tableau/B de l'E-Flexer sur son modèle 3D : 12,93 / 13,90 = 0,93 de B/2. Un tableau plat de roulier à lignes d'arbres sur chaises (P5 « tableau plat et large ») rend ce rapport vraisemblable ; 0,60 ne l'est pas.
- Appliquer 0,93·B/2 aux rouliers à tableau large (E-Flexer, Côte d'Opale, Pride of Kent, Barfleur, Coraggio) : 12,93 ; 11,9 (avec B réel 27,8) ; 13,2 ; 10,8 ; 12,4. Le porte-voitures K est un cas à part (poupe de car carrier, tableau souvent plus étroit, aérien) : à mesurer sur son modèle, pas de valeur proposée.
- Vérification possible sans téléchargement : lire une photo de poupe orthogonale affichée par une page publique avec B connu (rapport de pixels) ; aucune trouvée ici.
- Décision à ETDEL (règle 9 et `contour_contact_eflexer.md` § 4) : fixer la valeur, ou accepter 0,93·B/2 en `# ESTIME`.

## Sources consultées
- Deltamarin, Stena Estrid : https://deltamarin.com/references/ropax_ferry/stena-estrid/ (B 27,80 ; Loa 214,50) ; PDF : https://deltamarin.com/app/uploads/pregenerate_pdf/stena-estrid.pdf (images non lisibles).
- Stena RoRo, Estelle (version allongée, B 27,8) : https://stenaroro.com/news/stena-roro-delivers-extended-e-flexer-ropax-to-stena-line ; C-Flexer (30,4 m, autre navire) : https://stenaroro.com/cases/e-flexer/
- Deltamarin, Barfleur : https://deltamarin.com/references/ropax_ferry/barfleur/ (B 23,30 ; Loa 157,65) ; Wikipédia MV Barfleur.
- Wikipédia, MS Pride of Kent : https://en.wikipedia.org/wiki/MS_Pride_of_Kent (B 28,3 ; Loa 179,7 ; T 6,27).
- Dover Ferry Photos Forums, Coraggio/Athena Seaways : https://www.doverferryphotosforums.co.uk/?p=81858 (historique, pas de B).

## Références
Documents utilisés : `D:\CLAUDE_CODE\_SIMU\.claude\taches\recherches_simulateur.md` ; `.claude\taches\journal\contour_contact_eflexer.md` ; `Pytheas\navires\*\navire.toml` (sections [dimensions], [sources]).
Documents utiles : `docs\40_navires.md`, `docs\recherches\ferry_eflexer_estime.md`, `docs\recherches\j8_navires_3d.md`, `Pytheas\pytheas\serveur\physique\contact.py`.
