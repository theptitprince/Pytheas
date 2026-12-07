<!-- ETDEL © 2026 — journal monde_remarquables_estuaire (agent monde_3d) -->
# Remarquables de l'estuaire dans la banque de `chantiers\fusion_seine`

**Cause** : `banque_remarquables --zone seine_estuaire` s'arrêtait sur `ancien_phare_avant_port_honfleur`, absent de la bibliothèque d'ETDEL : modèle fait de zéro par `banque_remarquables_seine.py` (sortie `build/banque_neufs_seine/`, jamais entrée dans la banque, cf. journal `monde_seine_terre.md`, « À porter ailleurs »). Le « absent » de la chaîne (`tour_telecom_honfleur`) n'était que le premier modèle de la bibliothèque non encore remis à la charte.

**Fait**
1. Entrée dans la banque des 6 modèles de Honfleur nommés par la fiche, tirés de `build/banque_neufs_seine/` (.glb, .json, entrée de `catalogue_ajouts.json` ajoutée au catalogue) : ancien_phare_avant_port_honfleur, chapelle_augustines_honfleur, honfleur_quai_sainte_catherine, hotel_de_ville_honfleur, lieutenance_honfleur, saint_etienne_honfleur.
2. `banque_remarquables --zone seine_estuaire` (sans `--lointain`, la fiche n'a rien d'autre à exiger ; `banque_remarquables_neufs` non lancé : c'est l'outil du Havre) : 6 modèles de la bibliothèque remis à la charte, avec leur .glb : ancien_phare_honfleur, eglise_de_honfleur, feu_la_falaise_des_fonds, feu_la_falaise_des_fonds_10m, tour_telecom_honfleur, vigie_honfleur.
3. Les 11 autres modèles neufs de la Seine (raffinerie, usines) ne sont nommés par aucune fiche : non ajoutés.

**Octets** : 167 fichiers sous `banque/` avant (catalogue 28c97a01…), 185 après (catalogue a4e3accf…, 134 entrées). Aucun fichier existant changé, aucune des 122 entrées existantes changée (comparées à HEAD). Deux passes de l'outil : mêmes SHA-256 sur tout `banque/`.

**Vérifié** : tout `modele = "…"` des fiches de zone est au catalogue ; tous les `chemin` du catalogue existent ; contrôle de l'outil « conformes au catalogue » passé.

**Non vérifié** : chaîne du monde non lancée (consigne) ; `build/banque_neufs_seine/` pris tel que daté du 19/11/2026, non régénéré (sources IGN inchangées présumées) ; les modèles de Honfleur n'ont pas été validés sur planche par ETDEL à ma connaissance (journal `monde_modeles_seine.md`) ; la planche écrite dans `build/apercus/seine_estuaire/` non regardée ; fiches de zone autres que la Seine : seul le test « nom au catalogue » est fait, pas le fichier posé.

**Commit** : voir `git log -1` de `chantier/fusion_seine`.

## Suite : variantes à l'échelle (message de l'orchestrateur)
- **Cause** : `saint_etienne_honfleur_23m` (SES-BUISGL-0003, amer de 23 m, modèle de 16,04 m, écart > ECART_ECHELLE). `banque_remarquables.produire` saute les modèles faits de zéro (`provenance` « modélisé de zéro ») : aucun outil ne tirait leurs variantes.
- **Outil** : `outils/monde_3d/banque_remarquables.py` complété (`echelonner`, `variantes_neufs`, appelées dans `produire`) : même règle `generer.variante`, échelle uniforme des sommets autour de l'origine (jupe et collision comprises), texture et images gardées, entrée du catalogue tirée de celle du neuf (`variante_de`, `charte.echelle`, dimensions et jupe à l'échelle). Résultat : `saint_etienne_honfleur_23m` à l'échelle 1,4339 ; seule variante manquante.
- **Contrôle sans la chaîne** : script jetable qui, pour chaque maître à remarquables (seine_estuaire, antifer, le_havre, port_2000, havre_bassins), lit le maître et la fiche, construit le sol (`monde.sol_maitre`) et appelle `generer.placements` : aucun « absent » ; 11, 10, 41, 35 et 0 poses. Les maîtres `base*` n'ont pas de `[niveaux]` (aucun remarquable) et `essai` n'a pas ses couches : non contrôlés.
- **Octets** : 185 → 186 fichiers sous `banque/` ; aucun fichier existant changé ; deux passes aux mêmes SHA-256. Catalogue : 135 entrées ; les 122 d'origine inchangées ; la seule entrée antérieure touchée est `saint_etienne_honfleur`, ajoutée par mon premier commit, dont `variantes` liste désormais la variante (convention des autres modèles).
- **À regarder par ETDEL** : la variante grossit l'église de 43 % (16,04 → 23 m) ; si 23 m est la hauteur du clocher voisin et non de l'église, c'est le `HEIGHT` du maître qu'il faudrait revoir, pas le modèle.
- **Non vérifié** : la chaîne du monde ; le rendu de la variante dans Godot.

## Références
Utilisés : tâche `monde_remarquables_estuaire.md` ; `docs/30_monde.md` § 7.9 ; en-têtes de `banque_remarquables.py` et `banque_remarquables_seine.py` ; journaux `monde_seine_terre.md`, `monde_modeles_seine.md`.
Utiles : `config/zones/seine_estuaire.toml`.
