# Marée : contrôle de la zone des plans d'eau (monde_socle, chantier/maree_plans_eau, 057efe0)
- Fusion de chantier/3D (65c2297) faite, avance rapide.
- `maree_cours_eau.controle_zone` (pure) appelée par `plans_eau()` : refus (assert) avec id, maître, surface hors emprise en m² ; tolérance 1 m² (arrondi, ESTIME) ; le prolongement n'est pas contrôlé.
- Essai : `maree_plans_eau_essai.py` (zone dedans, arrondi < 1 m², zone dehors refusée, prolongement dehors accepté) : passé.
- Plans (ha), avant -> après : PDM-PLANS-0001 276,01 -> 125,83 ; 0002 2,36 -> 2,36 ; 0003 0,94 -> 0,92 ; HBF-PLANS-0001 964,47 ; 0002 3,57 ; 0003 1,08 ; bief-way-28590322 144,63 -> 144,6 (inchangés).
- Masques : 4 (1,24 ; 420,74 ; 356,48 ; 0,65 ha) -> 3 (masque-001 425,88 ; masque-002 356,48 ; masque-003 0,65 ha) : le 1,24 ha a rejoint les 420,74 -> 425,88 ha.
- fleuves.json aux mêmes octets (absent du diff) ; aucune fiche ni maître touché.
- build\ relié le temps du lancement, ôté ensuite. Deux passes (--controle) non rejouées.

Références : docs/30_monde.md ; journal/monde_maree_plans_eau.md ; config/zones/port_2000.toml.
