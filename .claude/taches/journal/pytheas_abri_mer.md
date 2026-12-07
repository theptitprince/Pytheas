<!-- ETDEL © 2026 — compte rendu de la tâche pytheas_abri_mer (agent Pytheas) -->
# Mer d'un monde en pyramide : masque terre-mer et teinte, voie B (23/11/2026)
## Proposition de format (à faire valider ; miroir Phileas : `reseau/protocole.gd` l. 302 (rôle, préfixe), `client_pytheas.gd` l. 1130-1135 (rôle voulu), l. 1248 (aiguillage), l. 1195 (préfixe))
- **Pas de champ neuf** dans le message « zone » : une entrée de plus dans `zone.paquet.fichiers`, `{chemin: "carte/mer/index.json", role: "mer", taille, sha256}`. Elle n'existe que pour un monde en pyramide (index des tuiles au format 2) : absente des anciennes zones et de `essai`. Un poste qui ne connaît pas le rôle l'ignore. PROTOCOLE reste 1.
- Constantes : `ROLE_FICHIER_MER = "mer"` ; `PREFIXES_SECONDAIRES` reçoit `"carte/mer/"`.
- `index.json` (en-tête commun) : `format` 1, `monde` (version de monde.json), `pas_m` 25, `cellules` 512, `taille_m` 12800, `type` "uint8", `compression` "zlib", `ordre_lignes` "sud_vers_nord", `codes` {terre 0, hors_monde 255, eau_min 1, eau_max 254}, `cote_origine` (−8,0 sur manche), `pas_cote` 0,5, `reference` "zero hydrographique", `pieces` [{x, y, chemin, taille, sha256}] triées Sud puis Ouest.
  - x et y : coin sud-ouest de la pièce, en m Lambert Manche, multiple de 12 800.
- Pièce `carte/mer/<colonne>_<ligne>.bin` (colonne = x / 12 800, ligne = y / 12 800) : flux zlib, niveau 9, de 512 × 512 octets, lignes du Sud vers le Nord, maille j de la ligne i centrée en (x + 12,5 + 25 j, y + 12,5 + 25 i).
  - Godot 4.7.2 la lit par `decompress(262144, FileAccess.COMPRESSION_DEFLATE)`, mêmes octets que Python (contrôlé).
  - Code : 0 terre, 255 hors du monde (mer du large), sinon eau : cote au ZH (positive vers le bas, estran négatif) = cote_origine + (code − 1) × 0,5, bornée à 118,5 m.
- Pièces secondaires, servies par `fichier` sans changement de `reseau.py`, demandées autour du navire seulement ; **dans l'empreinte du paquet** (condition de l'orchestrateur) ; ni physique ni radar ne les lisent.
## Calcul (`pytheas/commun/mer.py`, neuf, 141 lignes ; `zone.py` +11/−4 ; `protocole.py` +5/−1 ; `PROTOCOLE_RESEAU.md` +3/−2 ; exemples `zone_mer.json`, `fichier_mer.json`, `invalides/zone_mer_sans_sha256.json`)
- Source : les mosaïques de `BathymetrieNiveaux` (15, 13, 25 m de la base, 11, 9) et la règle « à terre » du serveur (cote < `zh − pm95`). Aucune autre donnée.
- Échantillonnage : au pas de 5 m dans une pièce que touche un niveau de 5 ou 10 m, au centre de la maille ailleurs. Chaque échantillon prend la maille du niveau **le plus fin** qui en a une : le fin l'emporte, jamais de OU entre niveaux.
- Terre si **un** échantillon est terre (maximum). Sinon, cote = moyenne des échantillons en eau, quantifiée au demi-mètre (`# ESTIME`, choix pour la teinte).
- Cache : `monde\manche\carte\mer\`, refait si la version du monde ou `FORMAT_MER` change, ou si une pièce manque, n'a pas sa taille ou sort de `carte/mer/` (contrôlé : version changée et pièce tronquée → refait, identique au bit). L'index est effacé avant d'écrire, puis réécrit en dernier (tmp et `os.replace`).
- `construire.ps1` exclut déjà `carte\` des deux côtés : rien à changer. Le dossier d'essai refait sa mer au premier lancement (environ 8 s).
## Contrôles (monde copié : version **9d4c347dc26a**, pas 0136c6976848 comme l'attendait la tâche ; chiffres pour cette version)
1. **Fichiers** : 211 pièces, 3,58 Mo en tout (277 o à 74 Ko, médiane 12 Ko ; 256 Kio sans compression), plus un index de 38 Ko.
   - Chargement de `manche` : 12,0 à 12,8 s avec la production, au lieu de 4,1 s avant (mer : environ 8 s). Avec le cache : 4,6 s.
   - Message « zone » : 31 955 → 32 093 octets ; 64 balises, comme avant.
2. **Le Havre** : `captures\abri_mer\mer_havre_port.png` (6,4 × 4,4 km), `mer_havre_large.png`, `mer_manche.png`.
   - Digues Nord et Sud en traits continus d'une maille. Quais en terre ; bassins, avant-port et Port 2000 en eau.
   - Plus à l'Est, le canal et des bassins sont en terre : leur cote vaut −7,96 m, soit 2 cm au-dessus de la PM95 (niveau du plan d'eau), et `zone.a_terre` dit aussi terre. C'est une question de donnée et de règle, pour l'orchestrateur et Monde.
   - Les basses terres sous la PM95 (marais de la Dives et de l'Orne, rive Sud de la Seine) sont en eau, en estran : c'est la règle « à terre » du serveur. Pour le fetch, Phileas les tiendra pour terre au-dessus de la marée du moment.
3. **Déterminisme** : deux productions de zéro identiques au bit (`diff -r`).
4. **Anciennes zones**
   - `essai` : message et empreinte identiques au bit (`dec9e2db…`), pas de mer ; aucune zone au format 1 installée (code gardé par `if pyramide`).
   - `rejouer derniere` (session `essai` de 10 s enregistrée avant la modification) : IDENTIQUE au bit.
   - Essais (copiés dans `tests\` de la copie, non versionnés ; protocole, pyramide, fonds, Lambert, conventions, dépôt, déterminisme, serveur ; neuf : `tests\noyau\test_mer_monde.py`, jetée de 10 m, fin prioritaire, hors monde, cache) : 691 passés, 9 sautés (dont les 3 constantes Python/GDScript, Phileas absent de `chantiers\` : miroir non comparé), 1 échec, `test_monde_carte_radar::…buisgl[manche]`, le même sur b25af53 sans mes modifications (version du monde).
   - Empreinte de `manche` : 126aad5d… → 81a9f015… Attendu, puisque la mer y entre.
**Commit** : 2eb664c et 51133e5 (chemins du cache contrôlés) sur `chantier/abri_mer`. Identité theptitprince, sans mention de l'outil. Pas de push, pas de fusion.
**Écart** : la session de rejeu a été écrite par le lien `enregistrements` de la copie, qui pointe sur `Pytheas\enregistrements\sessions\2026-11-23_231835_essai_eflexer_petits_fonds\`. La suppression m'a été refusée : à retirer par l'orchestrateur, car c'est désormais la « derniere » pour tout autre agent.
## Non vérifié
Lecture et affichage par Phileas (autre agent) ; exécutable construit ; serveur sur `manche` avec un poste et transfert réel des pièces ; durées prises sur un PC chargé. L'empreinte de `manche` dépend aussi de la version de zlib (même machine, § 4.8).
## Références
**Utilisés** : tâche `pytheas_abri_mer.md` et conditions de l'orchestrateur des défauts ; `CLAUDE.md` ; `docs/00_cadre.md` § 4.8 ; `docs/30_monde.md` § 7.12.1 ; journal `phileas_monde_reseau.md` (point 7) ; `zone.py`, `bathymetrie.py`, `rendu_s57.py` (`rendre_monde`), `reseau.py` (`_fichier`), `PROTOCOLE_RESEAU.md` ; Phileas `poste/vue3d/abri.gd`, `reseau/client_pytheas.gd`.
**Utiles** : scripts du scratchpad `abri_mer\` (`empreintes.py`, `image_havre.py`, `lire_mer.gd`).
