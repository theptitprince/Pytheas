# Journal — taille du message TCP « navires » (15/11/2026)

## Fait
- Mesure : voir la tâche (`.claude/taches/protocole_message_navires.md`) ; maximum 18 navires mêlés, 14 E-Flexer avec l'ancienne limite.
- Décision d'ETDEL : limite relevée, sans plafond de nombre. `TAILLE_MAX_LIGNE` : 65 536 → 524 288 o.
- Chantier `protocole_navires` (Pytheas, branche `chantier/protocole_navires`, commit 13f7fb0) : `pytheas/commun/protocole.py`, `PROTOCOLE_RESEAU.md`, commentaire de `zone.py`, `CHANGELOG.md`.
- Chantier `protocole_navires_phileas` (Phileas, branche `chantier/protocole_navires`, commit 348be07) : `reseau/protocole.gd`.
- `docs/20_instruments.md` (J21) : « message à découper » remplacé par la limite actuelle.
- Contrôle (non versionné) : `Pytheas/tests/navires/test_message_navires.py` ; passe sur le chantier, échoue sur main.

## Vérifié (sortie réelle)
- Serveur du chantier, scénario de 60 navires en zone essai (message navires 246 105 o) : « exercice lancé (…) 60 navire(s) », PRET.
- Cabine Phileas du chantier (`--role conning --navire n00`) : « session établie (…) scénario trafic_60 », états reçus. Cabine Phileas de main sur le même serveur : « ligne TCP de plus de 65536 octets (au moins 75436) », nouvel essai toutes les 2 s : les deux dépôts vont ensemble.
- Poste instructeur Phileas du chantier : session établie, carte S-57 lue.
- Ajout en direct d'un E-Flexer par un client instructeur : accepté, message navires de 61 navires (250 713 o) reçu.
- `tests/serveur` et le contrôle : 146 réussis.

## Non vérifié
- Temps de lecture de 250 ko sur la tablette Android.
- Banc complet non relancé (KVLCC2 seul, conforme) : aucune physique touchée.
- Chantier radar non fusionné : sa marge de 120 o par navire est comptée dans le contrôle.

## Pour la suite
- État à moitié changé quand un message ne se code pas (préparation, lancement, ajout en direct) : toujours possible au-delà de 512 Kio ; question ouverte n° 5 de docs/00_cadre.md.
- Fusionné dans main le 15/11/2026 sur décision d'ETDEL (Pytheas 13f7fb0, Phileas 348be07, avance rapide ; banc KVLCC2 conforme) ; chantiers retirés ; dossier d'essai à reconstruire au jalon.

## Références
Documents utilisés : `pytheas/commun/protocole.py`, `pytheas/commun/PROTOCOLE_RESEAU.md`, `pytheas/serveur/commandes.py`, `pytheas/serveur/reseau.py`, `pytheas/serveur/salle.py`, `Phileas/reseau/protocole.gd`, `Phileas/reseau/client_pytheas.gd`, `docs/20_instruments.md`.
Documents utiles : `docs/00_cadre.md`, `docs/90_organisation.md` (§ 14.6).
