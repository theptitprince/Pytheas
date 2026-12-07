<!-- ETDEL © 2026 — journal : alerte echouage levée tant que le navire est figé pour cause echouage -->
# Alerte `echouage` et figeage

Commit 38d4631 sur `chantier/alerte_echouage` : `publication.py`, nouvelle `_alerte_echouage(fond, etat)` utilisée aux deux endroits (trafic, joué) ; alerte = critère publié OU `discrets["fige"]["cause"] == "echouage"`.
Test (non suivi) : `D:\CLAUDE_CODE\_SIMU\chantiers\alerte_echouage\tests\scenarios\test_alerte_echouage.py` (4 cas : figé echouage joué et trafic, figé ouvrage, non figé, cas limite).
Trafic : même écart, prouvé (test en échec avant la correction pour joué et trafic, vert après). Rejeu F3 : seule la colonne `alertes` diffère (711 lignes, pas 33000 à 68540, alerte maintenant levée dès le figeage) ; reste identique.

## Références
`journal\recette_alerte_echouage.md`, `docs\10_physique.md` § 5.10.
