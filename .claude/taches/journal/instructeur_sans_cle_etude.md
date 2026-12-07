<!-- ETDEL © 2026 — compte rendu : poste instructeur sans clé, étape 1 (étude, lecture seule) -->
# Poste instructeur sans clé — étude (17/11/2026)

Lu dans `main` de Pytheas et de Phileas, rien lancé, rien modifié. Non lu : `chantiers\`.

## 1. Ce qui porte la clé (main)
- **Serveur** `pytheas/serveur/__main__.py` : en-tête 39-44 ; `_OPTIONS_SCENARIO` 103 ; aide `--instructeur` 120-123 et option `--cle-fichier` 124-126 ; `tirer_cle` 362, 380 ; `cle_instructeur=cle` 395 ; écriture du fichier 388, 409-414, 418-420, 431, 447-450 ; `_GardienInstructeur` 609-650 (`fichier_cle`, `nouvelle_cle`, `changer_cle` 631-637, chemin passé 640).
- `pytheas/serveur/poste_instructeur.py` : en-tête 1-14 ; `secrets`, `os`, `shutil`, `tempfile`, `LONGUEUR_CLE` 19-28 ; `NOM_FICHIER_CLE`, `tirer_cle`, `FichierCle` 30-61 ; `commande_instructeur` 111-124 (`--cle-fichier`) ; `lire_cle` 127-133 (n'est appelé nulle part) ; `__all__` 136.
- `pytheas/serveur/reseau.py` : en-tête 66-68, 80-81 ; paramètre 341 ; `_cle_instructeur` 391-396 ; `cle_instructeur`, `changer_cle` 520-527 ; contrôle 711-721 (`secrets` reste, pour les jetons, 737).
- `pytheas/commun/protocole.py` : commentaires 14, 297 ; `LONGUEUR_CLE` 505-506 ; schéma du bonjour 1750 (`"cle": chaîne ou null`, facultatif).
- `PROTOCOLE_RESEAU.md` : 99, § 3.1 127-138, exemple 320, tableau 332, 1173, `LONGUEUR_CLE` 1909, 1963, 2153, 2168, 2171 (29-30 et 2045-2048 : historique, gardé).
- `exemples_protocole/` : `"cle": null` dans 10 bonjour, clé dans `bonjour_instructeur.json`, `invalides/bonjour_cle_nombre.json`.
- `pytheas/lanceur/__init__.py` : commentaires 12-13, 263 seulement. `pytheas/outils/mesure_charge.py` : 15, 449-457, 486-487, 607-614, 983, 994 (passe `--cle-fichier` : casserait si l'option part).
- **Tests** : `tests/serveur/conftest.py` 179, 187, 204-206, 228 ; `tests/serveur/test_roles.py` 19-24, 29, 42-61.
- **README** : `README.md` 166-168, 180-181, 408 ; `README.en.md` 164-166, 178-179, 399. `installation/` (construction, `.bat`, notices) : rien (les « clés » de `construire.ps1` et de `NOTICE_ANDROID.md` sont celles de la signature Android).
- **Phileas** : `reseau/protocole.gd` 44, 350, `bonjour()` 1730-1739, `_canonique_bonjour` 2614 ; `reseau/client_pytheas.gd` 20, 144-147, 936 ; `poste/arguments.gd` 35, 103, 191, 309-313, `lire_cle` 361-374 ; `instructeur/instructeur.gd` 4-5, 16-19, 97, 344-345. Aucun test GDScript ne la porte.
- **Consignes** : `docs/50_postes.md` § 10.2 92-95 et À faire 653-655 ; `docs/00_cadre.md` À faire 343.

## 2. Fermer puis rouvrir aujourd'hui
- **Par le lanceur** (`Pytheas.exe`, serveur avec `--instructeur`) : poste fermé → message dans la console ; Entrée → clé neuve, nouveau fichier, `changer_cle`, nouveau poste. Marche (c'est l'essai réel d'aujourd'hui). Un poste lancé à la main avec `--cle-fichier <fichier en cours>` (chemin lisible dans le journal) marche aussi tant qu'Entrée n'a pas tiré une autre clé.
- **Lancé seul, même PC** (double-clic sur `Pytheas-Instructeur.exe`) : pas de `--cle-fichier` → bonjour sans `cle` → `refus` « clé absente ou fausse ». **Échec.**
- **Autre PC** : le fichier de clé est dans un dossier temporaire du PC du serveur → `refus`. **Échec.** De plus, le poste se connecte à 127.0.0.1 par défaut (`arguments.gd` 84) : il faut `--serveur IP` ; il n'a pas d'écran d'accueil ni d'adresse mémorisée (contrairement au § 10.2).
- **Serveur seul** (`--sans-instructeur`, ou `python -m pytheas.serveur`) : la clé est tirée (380) mais jamais écrite sans `--cle-fichier` → aucun poste instructeur possible.

## 3. Plus petit changement
Supprimer la clé, sans rien mettre à la place (§ 4.4 : jamais exposé sur Internet) : dans `_motif_refus_role`, seul reste le contrôle « un poste déjà connecté » (722-723). Tout le reste est du retrait : option `--cle-fichier`, `tirer_cle`, `FichierCle`, `lire_cle`, `changer_cle`, `LONGUEUR_CLE`, `client.cle`, `arguments.lire_cle`. Le gardien (ouverture par le lanceur, Entrée qui rouvre) est gardé, sans clé. Aucun ajout de code.
- **Un seul poste actif** : le code refuse le second tant que le premier est connecté (`instructeur_connecte`, 530-532) ; le poste refusé réessaie seul toutes les 2 s (`DELAI_RECONNEXION`, `client_pytheas.gd` 111) et le dit dans son bandeau (`instructeur.gd` 1994-1999). C'est le plus simple : rien à écrire. Le § 10.2 dit l'inverse (« le dernier ouvert prend la main, l'ancien passe en lecture seule ») : question 1.
- **Session restée ouverte sans poste** (PC figé, câble arraché) : l'abonnement UDP n'est plus renouvelé ; `_expirer` (1956-1972) coupe la session après `DUREE_ABONNEMENT` = 5 s ; le nouveau poste entre à son essai suivant, soit environ 7 s au plus. Vérifié en lisant le code, ni essayé ni couvert par un test.

## 4. Protocole
`bonjour.cle` est déjà facultatif (chaîne ou null) et un champ inconnu est ignoré (règle 5) : **la version reste 1**. Je retiens de **retirer le champ** du schéma (Python 1750, GDScript 1734-1739 et 2614), des 11 exemples, et de supprimer `invalides/bonjour_cle_nombre.json` (sans le champ, il deviendrait valide). L'autre solution (le garder et l'ignorer) laisserait un champ mort. Fenêtre d'une version précédente : elle envoie `cle` au nouveau serveur, qui l'ignore et l'admet ; dans l'autre sens, un nouveau poste est refusé par un ancien serveur. Aucun effet pour les cabines. Les exe du dossier d'essai sont construits ensemble, donc ce cas ne se présente pas.

## 5. Étapes (ordre)
1. **Serveur et protocole (Pytheas, périmètre principal ; sous-agent Sonnet)**, `chantiers\instructeur` : `reseau.py`, `serveur/__main__.py`, `poste_instructeur.py`, `protocole.py`, `PROTOCOLE_RESEAU.md` (+ une ligne d'historique), `exemples_protocole/`, docstring du lanceur, `outils/mesure_charge.py`, `tests/serveur/conftest.py`, `test_roles.py` (supprimer les deux tests de clé fausse, garder « un seul poste » sans clé). Essai : `pytest tests/noyau/test_protocole.py tests/serveur/test_roles.py tests/serveur/test_sessions.py`.
2. **Phileas réseau (`interface`)**, `chantiers\instructeur_phileas` : `protocole.gd`, `client_pytheas.gd`, `arguments.gd`. Essai : `godot --headless --path ..\Phileas --script res://outils/verifier_protocole.gd` (exemples lus à l'identique).
3. **Poste instructeur (`instructeur`)**, même chantier : `instructeur.gd` (en-tête, 344-345). Dépend de `arguments.lire_cle` retiré à l'étape 2 : à fusionner avec elle.
4. **Écrits (principal)** : README fr/en, `CHANGELOG.md`, `docs/50_postes.md` § 10.2 et À faire, `docs/00_cadre.md` À faire 343 (n'en retirer que la clé).
- 1, 2-3 et 4 peuvent tourner ensemble (fichiers disjoints) ; **1 et 2-3 se fusionnent ensemble** (exemples lus des deux côtés). Ensuite : `construire.bat`, puis l'essai d'ETDEL : Pytheas.exe, fermer le poste, double-clic sur `Pytheas-Instructeur.exe` ; depuis un autre PC, `--serveur IP`.
- **Fichiers communs avec les changements du jour** : `reseau.py` (diffusion de `cabines`, chantier `instructeur`) et `instructeur.gd` (cabine nommée d'office, chantier `instructeur_phileas`). Les lignes de la clé (reseau 66-81, 341, 391-396, 520-527, 711-721 ; instructeur.gd 4-19, 97, 344-345) sont a priori loin de ces changements, non vérifié (chantiers non lus).

## 6. Questions pour ETDEL (avec leur défaut)
1. **Deuxième poste ouvert** : refusé tant que le premier est connecté ; il se connecte seul dès que le premier se ferme (5 à 7 s si le premier PC est figé). *Défaut : comme aujourd'hui, et le § 10.2 corrigé.* Autre possibilité : le dernier ouvert prend la main et l'ancien passe en lecture seule, ce qui demande du code.
2. **Poste sur un autre PC** : adresse du serveur par `--serveur IP` (raccourci Windows). *Défaut : ce raccourci ; l'écran d'accueil avec l'adresse mémorisée (§ 10.2) viendra plus tard.*
3. **Entrée dans la console du serveur pour rouvrir le poste** : *Défaut : gardée.* Elle peut être retirée, puisque le double-clic suffit.

Note : sans clé, tout poste du réseau local peut prendre le rôle d'instructeur quand la place est libre. C'est conforme au § 4.4 (serveur jamais exposé sur Internet).

## Références
Documents utilisés : `CLAUDE.md` ; `docs/00_cadre.md` § 4.2, § 4.4, À faire 0.30.0 ; `docs/50_postes.md` § 10.2, À faire 0.30.0 ; `docs/90_organisation.md` § 14.1 ; `pytheas/commun/PROTOCOLE_RESEAU.md` § 3.1 et règle 5 ; fichiers de code cités ci-dessus (`main`, 17/11/2026).
Documents utiles : `.claude/taches/instructeur_sans_cle_etude.md` ; `tests/serveur/test_roles.py` ; `Phileas/outils/verifier_protocole.gd`.
