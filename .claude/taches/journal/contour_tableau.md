<!-- ETDEL © 2026 — journal : largeur au tableau du contour de contact (paramètre facultatif de fiche) -->
# Contour de contact : `[contact] demi_largeur_tableau` (30/11/2026)

Copie `chantiers\contour_tableau`, branche `chantier/contour_tableau` (base `main` 8dad577).

## Fait
- `pytheas/serveur/physique/contact.py`, `contour_coque` : lit `[contact] demi_largeur_tableau` w (m). Absent : `CONTOUR_COQUE` tel quel (même expression qu'avant, bit près). Présent : tableau (−0,50 ; ±w/B), hanche (−0,46 ; ±h), h placée entre la corde fin du flanc–tableau et le flanc 0,50 dans la même proportion que la hanche générique (0,43 entre sa corde 0,367 et 0,50, soit λ = 0,475) ; convexe pour 0 < w/B < 0,50, ValueError sinon. Seul lecteur de la fiche pour le contour : `contacts.py` et `exercice.py` passent par `contour_coque`.
- Fiches : `[contact]` avant `[apparence]`, `# ESTIME` avec la méthode demandée.
  - E-Flexer : B 27,8 → w = 0,93 × 13,90 = **12,93 m** ; hanche 13,56 m (0,4878·B) à x = −98,67 m.
  - Coraggio : B 26,6 → w = 0,93 × 13,30 = **12,37 m** ; hanche 12,97 m à x = −91,54 m.
- Écart à la proposition du journal `contour_contact_eflexer.md` : hanche 0,488·B au lieu de 0,48 (méthode écrite plutôt que formule ad hoc).
- Carte de Phileas inchangée (`FORME_COQUE` générique), aucun changement de protocole.

## Preuves
- Contour de tous les navires avant/après (scratchpad `contour_code\snap.py`) : 16 navires identiques au bit près, seuls E-Flexer et Coraggio changent (sommets 5 à 8).
- Tests ajoutés (`tests/hydro/test_contact.py`) : contour générique au bit près sans le paramètre (tous navires, paramètre retiré pour les deux), tableau et hanche aux valeurs voulues, refus de w = B/2 ; convexité : test existant sur tous les navires.
- `test_contact.py`, `test_figeage.py`, `test_portes_contact.py`, `test_quai_monde.py`, `tests/scenarios/test_trafic_a_quai.py`, `tests/noyau/test_monde_pyramide.py` : 166 passés, 8 sautés (zones `le_havre` et `port_2000` absentes de la copie).
- Décollage de l'E-Flexer tribord à quai, pivot sur l'arrière (ordres de G1 : propulseurs d'étrave −1, pas bâbord +0,3, tribord −0,3, barre 35° Td, jusqu'à 20 m d'écart), `Monde.avancer`, scratchpad `contour_code\accostage.py` (avant : fiche lue sans `[contact]`) :

| poste | contour | écrasement max | où | coin du tableau à la face (min) | figé | durée jusqu'à 20 m |
|---|---|---|---|---|---|---|
| Joannes Couvert | générique | 2,9 cm (33,8 s) | hanche x −98,7 | +1,58 m (jamais au contact) | non | 48,9 s |
| Joannes Couvert | tableau 12,93 | 2,2 cm (1,3 s, fin du flanc) | | −1,1 cm (29,5 s, au contact) | non | 47,8 s |
| quai 41 | générique | 5,2 cm (32,9 s) | hanche | +1,60 m | non | 45,1 s |
| quai 41 | tableau 12,93 | 4,0 cm (25,7 s) | hanche | −3,6 cm (25,9 s, au contact) | non | 44,0 s |

  Le coin arrière touche désormais la face et partage l'appui avec la hanche ; aucun événement ni figeage (vitesses d'approche sous 0,4 m/s), contact de pénalité annoncé par le module comme avant.
- Rejeu : séance `2026-11-30_082112_q41` (8dad577, E-Flexer posé au quai 41, sans contact arrière) rejouée par la copie : **identique au bit près** (302 lignes). Les séances où l'E-Flexer (ou le Coraggio) touche par la hanche ou le tableau ne se rejouent plus au bit près (le contour fait partie du calcul) : aucune n'a été rejouée (aucune à cette version de code n'a été trouvée) ; à noter à la version.

## Non fait, à l'agent principal
- Paramètre à décrire dans `docs/40_navires.md` (section fiche) et `docs/10_physique.md` § 5.10 (hors périmètre).
- Barfleur, Pride of Kent, Côte d'Opale : seconde étape. Porte-voitures K : pas de valeur.
- Banc non lancé.

## Références
Documents utilisés : `journal/contour_contact_eflexer.md`, `journal/recherches_r3.md`, `journal/recette_f2.md` ; `Pytheas/pytheas/serveur/physique/contact.py` ; scratchpad `g1` (poses, ordres).
Documents utiles : `docs/10_physique.md` § 5.10, `docs/40_navires.md`, `docs/recherches/j6a_contacts_accostage.md`.

## Textes de consignes (30/11/2026, pour l'agent principal ; rien n'est écrit dans `docs\`)

### 1. `docs/40_navires.md` § 8.1
Ancrage a : ligne de tableau, entre `[fiche]` et `[apparence]` :
```
| `[contact]` | Facultative : `demi_largeur_tableau` (m), contour de contact | § 5.10 |
```
Ancrage b : puce, après « **Navire joué** … » et avant « Sections à ajouter avec leur module » :
```
- **`[contact]`** (facultative) : `demi_largeur_tableau` (m), demi-largeur du contour de coque au tableau pour le contact (§ 5.10). Absente : contour générique, au bit près. Posée pour les rouliers à tableau plat et large : E-Flexer (12,93 m) et Coraggio (12,37 m), à 0,93·B/2, `# ESTIME` (rapport tiré de la coque de l'E-Flexer dessinée d'après photos, 12,93 m sur 13,90 m ; aucun plan publié, recherche `journal/recherches_r3.md`) ; Barfleur, Pride of Kent et Côte d'Opale la recevront avec leurs largeurs publiées ; porte-voitures K : pas de valeur. Décision de l'orchestrateur général, par délégation d'ETDEL, 30/11/2026.
```

### 2. `docs/10_physique.md` § 5.10, puce « Géométrie »
Remplacer la puce « coque : contour convexe de 13 sommets (celui de la carte), à l'échelle de L_OA et de B ; » par :
```
  - coque : contour convexe de 13 sommets (celui de la carte), à l'échelle de L_OA et de B, tableau à ±0,30·B ;
  - fiche avec `[contact] demi_largeur_tableau` w (§ 8.1) : tableau en (−0,50·L_OA ; ±w), hanche en (−0,46·L_OA ; ±h), h placée entre la corde fin du flanc (−0,38 ; 0,50·B) – tableau et le flanc (0,50·B) dans la proportion de la hanche générique (0,43·B entre sa corde 0,367·B et 0,50·B, λ = 0,475) ; contour convexe pour 0 < w/B < 0,5 (refus sinon). Sans la clé, contour générique au bit près. Les séances enregistrées avant ce changement où l'E-Flexer ou le Coraggio touchent par l'arrière ne se rejouent plus au bit près (le contour fait partie du calcul) ;
```
