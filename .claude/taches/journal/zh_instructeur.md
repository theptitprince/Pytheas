<!-- ETDEL © 2026 — journal : marée publiée au poste instructeur comptée depuis le ZH du lieu -->
# zh_instructeur (30/11/2026)

`pytheas/serveur/publication_champs.py` : `_ecart_zh(fournisseur, n, e)` (ZH.f32 du lieu − ZH du monde, 0 sans grille ZH) retranché à la ligne « Marée » du navire et à la couche « Marée » de la carte (légende : même grille). Champ `maree` des flux `monde`/`etat` inchangé.
Essai : `tests/environnement/test_maree_zh_lieu.py` (6 tests passés ; non suivi par git). Brighton Marina absent de `ports.json` du monde distribué : concordance courbe de port / navire testée en reprenant `_zh_ports` à la position de Brighton.

## Références
Documents utilisés : `.claude/taches/journal/audit_zh_local.md`, `docs/30_monde.md` § 7.3.
