<!-- ETDEL © 2026 — passation des fusions de l'orchestrateur défauts à l'orchestrateur général (22/11/2026) -->
# Passation des fusions dans `main`

Décision d'ETDEL du 22/11/2026 (« Non, toi seul »), rapportée par l'orchestrateur général : c'est lui qui fusionne dans `main` et qui reconstruit `_SIMU_ESSAI`. Ordre donné par ETDEL : pyramide (fait), instructeur, configurateur, deux_temps.

## Déjà fait (orchestrateur défauts, 22/11/2026)
- **Pytheas** : d2c64b6 (fusion de pyramide 5b62681), e4c3dfd et 4ba6f6a (fiche `peche_chalutier_use` ré-estimée par l'outil d'après son modèle réimporté).
- **Phileas** : 7e0fea5 (fusion de pyramide a2163cb).
- **Réimport** dans `main` de `peche_chalutier_20m`, `peche_chalutier_use`, `ferry_barfleur` et `ferry_pride_of_kent` : écriture atomique, liens durs rompus. Le glb du 20 m est identique à celui de pyramide.
- **Suite rapide** : 2453 passés, 1 sauté, 4 xfail, 166 désélectionnés. Le seul échec (estimation du chalutier usé) est levé par e4c3dfd.
- **Empreintes** : seuls les deux chalutiers changent. `tests\banc\empreintes_reference.json` est en cours de régénération : `python -m banc.test_empreintes`, depuis `Pytheas\tests`, avec `PYTHONPATH=Pytheas;Pytheas\tests`. Ancienne version dans le bloc-notes de la session défauts.
- **Lancement réel** : serveur `le_havre_eflexer_maquette` sur 47420/47421, plus une cabine tout-en-un sans écran (`godot --headless --quit-after 1500`). Session établie, index du monde lus, aucune erreur. `port_2000` n'a pas été lancé.

## 1. instructeur (Pytheas et Phileas ensemble)
- **Branches** :
  - Pytheas `chantier/instructeur` (`chantiers\instructeur`, df2bd05 à 4916b0a) ;
  - Phileas `chantier/instructeur` (`chantiers\instructeur_phileas`, b43af8f à 1d48883).
- **Conflits** : aucun à la simulation (merge-tree enchaîné depuis `main` + pyramide, les deux dépôts). Le champ `cle` est retiré du protocole, version du protocole inchangée.
- **Tests à recopier** de `chantiers\instructeur\tests\` vers `Pytheas\tests\` :
  - `scenarios\test_statut_trafic.py`, `scenarios\test_trafic_a_quai.py` ;
  - `serveur\conftest.py`, `serveur\test_cabines_preparation.py`, `serveur\test_instructeur_cabines.py`, `serveur\test_roles.py`, `serveur\test_trafic_route_hors_zone.py`.
  - **Ne pas recopier** `hydro\test_figeage.py` : celui de `main` est plus récent (15/11, figeage à 0,4 m/s), celui de la copie date d'avant.
- **Contrôles** :
  - suite rapide : `.venv\Scripts\python.exe -m pytest -m "not lent" -q -p no:cacheprovider`, depuis `Pytheas` avec `PYTHONPATH=Pytheas`. Référence : 2453 passés avant, en plus les nouveaux ;
  - empreintes : aucun navire ne doit changer ;
  - lancement réel : poste instructeur et cabine.
- **Documents** :
  - `docs/50_postes.md` : § 9.3 (statut « à quai »), § 10.2 (un seul poste : le second attend ; pas de clé), question 19 ;
  - `docs/00_cadre.md` : « À faire » 0.30.0 ;
  - README fr et en, `CHANGELOG.md` : la clé du poste instructeur y figure encore.
- **Essais réels jamais faits** : état « à quai » sur `port_2000` et `le_havre`.

## 2. configurateur (Phileas)
- **Branche** : `chantier/configurateur` (`chantiers\configurateur_phileas`, 48275d8). Pas de conflit à la simulation.
- **Contrôles** : lancement du configurateur ; radar et ECDIS absents de la liste des contenus.
- **Documents** : `docs/50_postes.md` § 11.11.

## 3. deux_temps (Pytheas)
- **Branche** : `chantier/deux_temps` (`chantiers\deux_temps`, a6f9acf, 3346e2e, 990f50d). Pas de conflit à la simulation.
- **Tests à recopier** : `chantiers\deux_temps\tests\propulsion\test_machine.py` vers `Pytheas\tests\propulsion\`. `tests\releve_deux_temps.py` est un relevé, à garder seulement.
- **Contrôles** :
  - suite rapide ;
  - empreintes : seuls les navires à deux-temps peuvent changer, tout autre écart est une régression ;
  - banc complet (fait le 17/11 sur la copie : 2 h 26, aucune non-conformité, 15 écarts consignés) à repasser sur `main`.
- **Documents** :
  - `docs/10_physique.md` : § 5.4 (nouvelle loi), § 5.13 (E4-17, 18,2 L, 5,0), question 8 ;
  - note `docs/recherches/rtflex_manoeuvre.md`, l. 39-40.

## Hors de l'ordre d'ETDEL (à lui demander avant)
- **conning** : Pytheas 13adf5b et Phileas 3eaab22, ensemble. Champ facultatif `u_eau` au message `etat`, 24 exemples. Test à recopier : `chantiers\conning\tests\serveur\test_u_eau_verite.py`.
- **chalutier Phileas** : e408d9e (modèles trouvés depuis un chantier) et 9c08955 (gabarit `peche`). Pytheas `chantier/chalutier` est déjà dans pyramide.
- **consoles** : Pytheas 5ce68c6, consoles posées au dossier d'essai par `construire.ps1`.
- **plages** : Pytheas 3083055, déjà dans pyramide ; à la simulation, la fusion se résout sans conflit.
- **feux_jour** : Pytheas afb7e2a (part de instructeur : après lui) et Phileas 9c705ca. Test à recopier : `chantiers\feux_jour\tests\scenarios\test_feux_trafic.py`.
- Toutes ces fusions passent sans conflit à la simulation enchaînée.

## Références
Utilisés : `.claude\taches\orchestrateur_defauts.md` § 2 ; journaux `instructeur_*`, `configurateur_radar_ecdis.md`, `deux_temps_*`, `feux_jour_*`, `conning_u_eau_verite.md`, `plages_coins.md`. Utiles : `docs/90_organisation.md` § 14.
