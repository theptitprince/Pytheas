<!-- ETDEL © 2026 — compte rendu : page « Trafic et routes », « À quai », nombre tapé sans Entrée, vitesse sans route (17/11/2026) -->
# Trafic poste (17/11/2026)

Copie `chantiers\instructeur_phileas`. Rien de commité, aucune fenêtre, aucun serveur.

## Fichiers et lignes
- `instructeur/pnj/route_pnj.gd` l. 30 : libellé « À quai ».
- `instructeur/pnj/editeur_route.gd` l. 200, 379, 459 : `STATUTS_TRAFIC` → `STATUTS_POINT_ROUTE`.
- `instructeur/instructeur.gd` : `_input` (l. 403, défaut 1) ; connexion l. 332 et `_changer_vitesse` (l. 1538, défaut 2) ; notification l. 1404 (« Déplacement annulé : <motif> »).
- `instructeur/pnj/panneau_pnj.gd` : signal `vitesse_change`, champ `_vitesse_choisi` (à côté du cap), `vitesse_de`, vitesse dans `texte_ligne`, `_afficher_choisi` (valeur, grisé, infobulle) ; infobulle du cap sans la mention « éditeur de route ».
- `outils/verifier_trafic_poste.gd` (neuf) ; `outils/verifier_cabines_instructeur.gd` : le test du motif lit le nouveau texte.

## Défaut 1 : cause et correction
Cause : `SpinBox` applique son texte à Entrée ou à la perte du focus seulement ; boutons, listes, carte ne prennent pas le focus (`focus_mode = NONE`, carte en `_gui_input`). Le champ garde le focus, `.value` reste l'ancienne valeur.
Correction, un seul endroit : `PosteInstructeur._input` : à tout appui de souris, si le focus est dans une `SpinBox`, `apply()`. `_input` passe avant le clic. Couvre tous les champs numériques de toutes les pages, dont « Général » et « Environnement » (même défaut, même ligne). Le tout reste identique à « Entrée » (mêmes signaux `value_changed`, donc mêmes envois).

## « À quai »
Libellé dans la liste de création et du navire choisi (reçoivent `STATUTS_TRAFIC` d'office) ; absent des points de route (8 choix = « Inchangé » + 7). Le serveur colle ou refuse : en préparation, un refus remonte par `_sur_erreur` (« Refusé par le serveur : … »). La vitesse n'est pas modifiée par le statut : le champ reste actif (non inventé : à quai, le serveur décide).

## Vitesse d'un navire sans route
- Champ « nd » à côté du cap du navire choisi ; actif seulement sans route (avec route : vitesse des segments, éditeur de route).
- Préparation : `nv["vitesse"]` + `envoyer_preparation()` (même geste que statut et cap).
- Exercice : message existant `deplacer` (position et cap publiés, vitesse nouvelle ; « Appliquer sur place » de la page Général). Aucun message nouveau. Pas de notification d'accusé.
- Affichage : liste « … · 5,0 nd · … » ; champ = vitesse de départ (préparation) ou `vitesse_fond` publiée (exercice).

## Appelants et effet sur les gestes
- `_input` : ne consomme rien, ne fait qu'`apply()` ; clic/glissé des navires, « Placer », « Tracer », édition de route inchangés.
- `STATUTS_POINT_ROUTE` : lecteurs uniques l. 200, 379, 459, aucun autre.
- `_verifier_depot` : un seul appelant (`_sur_salle`) ; seul le texte change.
- `texte_ligne` : appelants `_afficher` seulement.

## Vérifications
- `godot --headless --path . --import` : aucune ligne d'erreur.
- `verifier_trafic_poste.gd` : 11 « ok », 0 échec (libellé ; « À quai » en création ; absent des points ; SpinBox à 10 avec « 0 » tapé, après un appui souris : 0 ; liste ; champ ; signal ; préparation).
- `verifier_prise_navire.gd` : 0 échec ; `verifier_cabines_instructeur.gd` : 0 échec (assertion du motif mise à jour).

## Défauts pris, douteux
- Liste du trafic reconstruite quand la vitesse publiée (0,1 nd près) change : une accélération la reconstruit à chaque état ; défilement possible. Non éprouvé à l'écran.
- Exercice : `deplacer` sur un navire avec un `vitesse_fond` non nul replace le navire à plat sur sa position publiée au pas suivant (comportement de « sur place »). Non éprouvé sur serveur.
- Champ vitesse en exercice : tant qu'il a le focus il n'affiche plus la vitesse publiée (comme le cap).
- L'essai court instancie un `PosteInstructeur` qui tente la connexion TCP locale (aucun serveur lancé, échec muet).
- Notification : motif seul après « Déplacement annulé : » (le nom du navire n'y figure plus, selon la consigne).

## Références
**Documents utilisés** : `.claude/taches/trafic_poste.md` ; `journal/trafic_verification.md` ; `journal/trafic_a_quai_4.md` ; `chantiers/instructeur/pytheas/commun/PROTOCOLE_RESEAU.md` (`deplacer`, `pnj`).
**Documents utiles** : `docs/50_postes.md` § 10.2.


## Étape B : quatre gênes d'emploi de la page « Trafic et routes » (17/11/2026)
Copie `chantiers\instructeur_phileas`, rien de commité, aucune fenêtre, aucun serveur.
- **Placer et Tracer armés ensemble** (constat 5) : `panneau_pnj.gd` l. 170 : le signal `change` de l'éditeur désarme « Placer » quand `editeur.tracer` est vrai (l'autre sens existait : `regler_placement`). Un seul appelant de `regler_placement(false)` ajouté, sans récursion.
- **Placer reste armé** (constat 11) : `panneau_pnj.gd` l. 192 : l'accusé d'ajout ne désarme plus (`_id_ajout` remis à −1, un ajout à la fois reste vrai). Se désarme par second appui sur le bouton, Échap (`_unhandled_key_input`, inchangé), « Tracer », ou changement de page (`instructeur.gd` l. 905, inchangé). Un refus gardait déjà le mode.
- **Virgule décimale** (constat 8) : `instructeur.gd` `_input` : pour un champ `SpinBox` focalisé, « , » → « . » puis `apply()` à Entrée (ENTER, KP_ENTER) et à tout appui de souris. Un seul endroit, tous les champs du poste (Trafic, route, Général, Environnement, configurateur). `_input` ne consomme rien. Non couvert : perte de focus par Tab (Godot applique alors le texte brut).
- **Liste du trafic** (constat 9) : `panneau_pnj.gd` l. 128 : minimum 8 × 28 px (au lieu de 88), `SIZE_EXPAND_FILL` vertical ; `instructeur.gd` : `panneau_pnj.size_flags_vertical = EXPAND_FILL` (le panneau remplit la colonne, la liste prend le reste). Ligne rouge choisie : `ALERTE.lightened(0.55)` (l. ~578), rouge normal sinon.
- **Mesuré en `--headless`** (colonne de 760 px, 12 lignes) : ligne 27 px, liste 224 px = 8,3 lignes, page 955 px (la colonne défile, `DefilementPnj`, comme avant : la page entière, éditeur de route compris, ne tient pas dans 760 px). Non mesuré : la colonne réelle à 1 600 × 900, la lisibilité du rouge éclairci sur la surbrillance, la liste qui s'agrandit quand la colonne dépasse la page.
- **Effet sur les gestes** : `prise_navire.gd` inchangé (prise inactive quand un mode est armé : `placement` et `editeur.tracer` toujours lus, `instructeur.gd` l. 1356) ; clic et glissé, tracé, édition de route, dessin de zone inchangés. Seul changement perçu : on enchaîne les navires sans réarmer.
- **Vérifications** : import sans erreur ; `verifier_trafic_poste.gd` 17 « ok », sortie 0 (nouveaux : Tracer désarme Placer ; « 2,5 » + Entrée = 2,5 ; « 7,5 » + appui = 7,5 ; liste ≥ 8 lignes) ; `verifier_prise_navire.gd` et `verifier_cabines_instructeur.gd` : 0 échec (fuites de RID à la sortie, bénignes, déjà là).
- **Non éprouvé** : l'accusé qui garde le mode armé (aucun client dans l'essai : lecture du code) ; le clavier réel (événements injectés).
