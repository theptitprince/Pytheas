<!-- ETDEL © 2026 — tâche : portes d'écluse, forçage, contact d'une porte fermée, feux des mâts (27/11/2026) -->
# Portes d'écluse : forçage, protocole, poste, contact, feux des mâts

Copie : `chantiers\portes_banc` (Pytheas, `chantier/portes_banc`, depuis `main` 176a7cc) ; Phileas : `git worktree add` → `chantiers\portes_banc_phileas` (`chantier/portes_banc`). Décisions : `docs\10_physique.md` § 5.8 (14, 24, 25/11/2026). Sassement et cycle VHF : hors tâche.

## Constats
- Livraison faite : `monde\manche\plans_eau.json` porte 10 `portes` (`id`, `nom`, `segment`, `entre`, `mats`) ; mâts sur HBF-PORTE-0001, 0002, 0003, PDM-PORTE-0001.
- Déjà dans `main` : `MareeMonde.portes`, `portes_ouvertes(t)` (pure du temps), `champs.portes {id, nom, ouverte, segment}`, couche de la carte instructeur.
- Figeage : `serveur/contacts.py` fige déjà un contact `OUVRAGE` au-delà de 0,4 m/s (cause « ouvrage ») : rien de neuf.

## Ce qui est fait
1. **État et forçage (Pytheas)** : `maree_monde.portes_effectives(t, forcees)` = ouverte dérivée ET non forcée, seul calcul de l'état (champs, contact, monde). Forçage dans `serveur/monde.py` comme les zones et la marée : `portes_forcees` (frozenset), `regler_portes()` déposé sous le verrou, appliqué au début du pas, `journal_portes`, instantané, restauration, troncature ; `commun/types.py` `ReglagesEnvironnement.portes_forcees` ; `serveur/journaux.py` ligne `{"pas", "genre": "portes", "forcees"}` ; `outils/rejouer.py` genre `portes`. Pas dans `EtatNavire` (état d'aucun navire), pas dans `MareeMonde` (reconstruit au réglage de marée). Le forçage ne touche jamais les niveaux.
2. **Protocole** (champs facultatifs, version inchangée, zones sans porte identiques à l'octet) :
   - instructeur → serveur : `environnement.portes_forcees` : tableau d'id (jeu complet), `[]` lève tout, absent ou `null` inchangé ; id inconnu → `erreur` avec motif, rien appliqué ;
   - serveur → instructeur : `champs.portes[].forcee` (booléen, absent = faux) ; `ouverte` = état effectif ;
   - serveur → cabines : `monde.portes_fermees` : id des portes **visibles en cabine** fermées (état effectif), absent si aucune ; rien d'autre (règle 4 : la porte et ses feux se voient).
   - `protocole.py`, `PROTOCOLE_RESEAU.md`, `exemples_protocole/` (4 valides, 4 invalides), `reseau.py` (`_environnement`), `publication_champs.py`, `publication.py`.
3. **Poste instructeur (Phileas)** : `reseau/protocole.gd`, `couche_champs.gd` (porte forcée tracée à part), `panneau_environnement.gd` (forcer fermée / lever, par clic ou liste) ; `verifier_protocole.gd` rejoué.
4. **Contact** : `physique/contact.py` `obstacles_porte` : deux faces `OUVRAGE` décalées de ±e/2, raideur du quai nu ; `EPAISSEUR_PORTE` = 1 m `# ESTIME` (ordre de grandeur d'une porte busquée en acier). Ajoutés à l'environnement local (`environnement/champs.py`) pour les portes fermées, visibles et proches, après les obstacles de la zone ; sans porte visible le tuple d'obstacles est inchangé (même objet).
5. **Visibilité** : clé `"cabine": true` par porte dans `plans_eau.json` (absente = non), posée par Monde à la livraison des modèles ouverte/fermée. Non visible : ni obstacle ni `portes_fermees`, toujours dans `champs`.
6. **Feux des mâts** : la cabine déduit 3 rouges / 3 verts de `monde.portes_fermees` ; rendu par `rendu3d` à la livraison des modèles (hors tâche).

## Vérifications
- Tests (copiés de `Pytheas\tests`) : `portes_effectives`, forçage, `cabine` ; Monde : dépôt, journal, instantané, troncature ; contact sur monde fabriqué : 0,3 m/s arrêté sans figeage, 0,5 m/s figé (cause « ouvrage », objet la porte), porte ouverte franchie, forcée fermée = contact, fermée non visible = rien ; exemples du protocole ; `pytest -m "not lent"`.
- Rejeu au bit près d'une session (forçage, levée, contact) ; empreintes du banc inchangées ; `champs` sans forçage identique à l'octet à 176a7cc.
- Essai réel : serveur du chantier sur `monde\manche` copié + poste instructeur : forcer HBF-PORTE-0001 à marée haute (rouge, marque de forçage), lever (vert), rejouer ; contact avec la porte marquée `cabine` dans la copie seulement, à 0,3 et 0,5 m/s.
- Essai « porte qui se ferme sur un navire à l'arrêt » : navire stoppé en travers, forçage au pas N, 60 s relevés ; critère : pas de divergence, pas de vitesse > 0,4 m/s ; résultat remonté.

## Lots
L1 état et forçage (`environnement`, Sonnet) → L2 protocole et publication (`environnement`, Sonnet) → L3 contact et `cabine` (`hydro`, Opus) et L4 poste (`instructeur`, Sonnet) en parallèle → L5 rejeu, empreintes, essai réel (`validation`, Sonnet).

## Questions (défaut entre parenthèses)
1. Forçage aussi en préparation et par scénario (`[environnement] portes_forcees`) ? (oui, même chemin que la marée)
2. Visibilité par clé `cabine` posée par Monde ? (oui ; l'autre voie lirait les noms de modèles de Phileas)
3. Navire coupé par une porte qui se ferme : seule règle du quai ? (oui ; si l'essai montre une éjection > 0,4 m/s ou un pincement instable, je reviens avec le chiffre)
4. Contact et `portes_fermees` codés maintenant, inactifs tant qu'aucune porte n'est `cabine` ? (oui)

Rapport : `.claude\taches\journal\portes_ecluse_forcage_l<n>.md`.
