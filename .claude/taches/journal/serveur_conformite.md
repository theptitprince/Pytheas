# Rapport — serveur_conformite (11/11/2026)

**Fichiers modifiés**
- `pytheas/serveur/monde.py` : `present()` (navire au monde au prochain pas, PNJ déposés en pause compris) ; `deplacer`, `ajouter_en_direct` et `retirer_en_direct` s'en servent ; `_appliquer_pnj` reste sous le verrou de bout en bout (§ 10.2).
- `pytheas/serveur/salle.py` : `deplacer` et `retirer_pnj` admettent un PNJ ajouté pendant la pause (`monde.present`).
- `pytheas/serveur/journaux.py` : `edition_zone()` : EDTN de chaque cellule publiée (lue dans son rendu) et empreinte du paquet, notées dans `session.json["zone"]` (§ 10.3).
- `pytheas/outils/rejouer.py` : `controler` signale « le monde a changé » si l'édition ou l'empreinte du paquet diffèrent.
- `pytheas/serveur/publication.py` : `Instantane` porte `navires` et `mesures` ; `navires_publies` copie `exercice.navires`, car le thread réseau ajoute ou retire du trafic pendant ce calcul.
- `pytheas/serveur/flux.py` : `instantane_mesure()` (thread physique) ; `Publication.mesures` lit l'instantané ; un instantané sans mesures ne fait partir aucune phrase et laisse l'intervalle ouvert jusqu'à l'échéance suivante, rien n'est perdu ; argument `periode` de `Flux` retiré.
- `pytheas/serveur/reseau.py` : `rappel_apres_pas` joint les mesures aux pas qui tombent dans les 1,5 pas d'horloge avant l'échéance de publication (`FENETRE_MESURES`), ou après si l'échéance est passée ; une panne de ce calcul est signalée par la publication. Asyncio ne calcule plus aucune mesure (§ 4.8).
- `pytheas/outils/rendu_s57.py` : commande `python -m pytheas.outils.rendu_s57 --zone essai` : les cellules de `paquet/ecdis/ENC_ROOT` sont rendues dans `carte/rendu_s57/` et `empreinte.toml` est réécrit (publiés, fichiers, empreinte globale par le calcul de l'ancien atelier, contrôlé sur l'ancien fichier) ; deux exécutions donnent le même fichier (§ 7.16).
- `monde/essai/paquet/` (hors git) : régénéré par cette commande. Le rendu publié datait de la 0.19.0, sans les niveaux de détail : 319 122 → 417 489 octets.
- `tests/serveur/test_deroule.py`, `test_sessions.py` : marques d'échec attendu retirées ; les deux tests passent.

**Vérifications**
- `pytest tests -q` (lents compris) : 2 260 passés, 5 échecs attendus, 2 échecs dans `tests/noyau/test_protocole.py` (FENETRES et STATUTS_AIS de `Phileas/reseau/protocole.gd` ≠ Python) : ces constantes sont dans Phileas, que l'autre session modifie ; aucun de mes fichiers n'est en cause.
- Serveur réel (`--duree 20`, ports libres, session enregistrée), puis `rejouer <session> --sans-trace-fine` : identique au bit près, code 0 ; `session.json` contient `editions {'XX5ESSAI': '1'}` et `empreinte_paquet`. Avec une édition falsifiée, le rejeu affiche bien « le monde a changé ».
- Phileas sans écran (`instructeur.tscn`, connecté au serveur sur la zone essai) : « carte S-57 carte/rendu_s57/XX5ESSAI.json lue », aucun « SCRIPT ERROR » (les erreurs en fin de journal viennent de l'arrêt forcé par `timeout`).
- `mesure_charge --cabines 2 --fenetres 5 --duree 30` : 11,6 % d'un cœur (pointe 17,3 %), contre 17,9 % à la dernière mesure ; ordres acquittés en 0,50 ms (1,13 ms avant) ; NMEA 35,7 datagrammes/s par fenêtre d'instruments, 0 erreur.

**Choix et doutes**
- Pour le point 3, les mesures ne sont pas calculées à chaque pas : cela coûterait +0,7 ms par navire, à cause de `navires_publies`, soit environ +50 % sur le pas, et beaucoup plus en ×20. Elles le sont aux pas qui précèdent l'échéance. Ce sont les mêmes mesures, au pas `fin` de l'intervalle, et les mêmes cadences en pas.
- Un instantané d'aperçu montré en pause par le réseau ne porte pas de mesures : ses phrases partent à l'échéance suivante.
- Je n'ai pas relevé de valeur NMEA de référence avant le changement : la comparaison des valeurs s'appuie sur le code (même fonction, même instantané), pas sur une mesure.
- Non traité : la route (`regler_route`) d'un PNJ ajouté dans la même pause est encore refusée (`monde.regler_route` teste `self.modeles`). Hors des tests demandés ; même correction possible avec `present`.
- Le rejeu ne compare pas l'édition des sessions enregistrées avant ce changement (clé absente).

**Hors périmètre**
- `pytheas/commun/zone.py` : rien à changer pour la carte (les publiés sont relus dans `empreinte.toml`).
- `opencpn.py` réécrit son `.ini` dans le paquet sans tenir `empreinte.toml` à jour : le SHA-256 publié se périme jusqu'au prochain `rendu_s57`.
- § 7.16 du document 30 : y ajouter la commande `python -m pytheas.outils.rendu_s57 --zone <zone>`, ainsi que dans la liste des commandes du CLAUDE.md (à faire par l'agent principal).
- Constantes de `Phileas/reseau/protocole.gd` à réaligner : FENETRES, STATUTS_AIS.

## Références

### Documents utilisés
- `docs/00_cadre.md` § 4.8 ; `docs/50_postes.md` § 10.2, § 10.3 ; `docs/30_monde.md` § 7.8.1, § 7.16.
- `.claude/taches/serveur_conformite.md`, `.claude/taches/brief_corrections.md`.

### Documents utiles
- `pytheas/commun/PROTOCOLE_RESEAU.md` § 7 (flux).
- OHI S-57 éd. 3.1 (DSID, EDTN).
