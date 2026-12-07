<!-- ETDEL © 2026 — journal monde_recette_chenal_sondes -->
# Recette : chenal à sondes jugé d'un seul côté
- `outils/monde_recette/recette.py` : nouvelle fonction pure `ecart_dragage` (avant `convergence`) ; contrôle « Cotes » (fonds dragués) : DRGARE d'une fiche avec `[fonds].sondes_dans_dragues` jugé d'un seul côté (échec : maille plus haute que la cote de plus de TOL), le reste à plat comme avant.
- Trace dans la ligne du rapport « Cotes » : par étendue d'un seul côté, mailles plus profondes et écart maximal, information non arrêtante. Valeurs attendues (SES-DRGARE-0005 : 20 046 mailles, 3,38 m) non vérifiées : recette du monde non lancée, selon la consigne.
- Test : `outils/monde_recette/test_chenal_sondes.py` (6 cm plus haut échoue ; fosse de 3 m passe et est tracée ; sans la clé échoue). Lancé : ok.
- Commit sur `chantier/fusion_seine` (message « Monde, travail en cours vers 0.29.0 — recette : chenal à sondes… »), identité theptitprince, sans push.
- Ligne d'écart des anomalies : suffixe « côté moins profond » pour un échec d'un seul côté.

## Références
- `.claude/taches/monde_recette_chenal_sondes.md`, `journal/monde_cote_chenal_honfleur.md`, `docs/30_monde.md` § 7.6.4, `outils/monde_s57/fonds.py:672`.
