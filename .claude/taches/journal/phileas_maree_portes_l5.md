# Journal L5 — portes d'écluse sur la carte du poste instructeur (Phileas, chantier/maree_portes)

- `reseau/protocole.gd` : `_canonique_champs` lit `portes` (facultatif, absent sans portes) : `{id, nom, ouverte, segment [[n, e], [n, e]]}` ; segment de deux points exigés, sinon refus.
- `instructeur/environnement/couche_champs.gd` : `portes`, `_dessiner_portes` (trait vert ouverte, rouge fermée, nom au survol à 8 px) ; conversion n, e → écran existante.
- `panneau_environnement.gd` : transmet `champs.portes` à la couche ; redessin au mouvement de la souris si des portes existent.
- Pas de légende (la carte n'en a pas par couche de ce type), pas de forçage, rien en cabine (vérité).
- Preuve : lecteur relu en headless (sans `portes` : inchangé, sans clé ; avec deux portes : forme canonique ; segment à un point : refusé).
- Capture : `captures\maree_portes\carte_instructeur_portes.png` (couche seule sur fausse carte, deux portes).
- Aucun processus laissé tournant.

Pas fait / pas vérifié : pas de trame d'exemple dans Pytheas (`exemples_protocole`, hors périmètre) ; `verifier_protocole.gd` non rejoué ; capture sans la vraie Carte2D ni serveur ; survol testé via `couche.curseur` seulement, pas à la souris réelle.

Références : `.claude/taches/phileas_maree_portes_l5.md` ; `docs/00_cadre.md` ; `docs/50_postes.md` ; `docs/30_monde.md`.
