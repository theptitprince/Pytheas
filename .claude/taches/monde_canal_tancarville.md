<!-- ETDEL © 2026 — tâche monde_canal_tancarville (agent monde_socle) -->
# Canal de Tancarville en eau dans la base (question 69)

Tu tournes sans personne pour te répondre : ne pose aucune question. Décide sur le défaut le plus fidèle et note tes choix dans le compte rendu. Ponytail ultra.

- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D`, à sa tête au lancement.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **À lire** dans `docs/30_monde.md` :
  - questions 48 (la Seine en eau dans la base, commit c09ee43, ton modèle), 65, 68 et 69 ;
  - § 7.6.4 (fond sans mesure) et § 7.6.6 (plans d'eau).
- **À lire aussi** : `config/region_manche.toml` `[seine]` ; les fiches `base.toml`, `base_seine_aval.toml` et `havre_bassins.toml` ; le journal `.claude\taches\journal\monde_plans_eau_havre.md`.

## Décision (orchestrateur général, par délégation d'ETDEL, 24/11/2026)
Un canal est de l'eau. La base met le canal de Tancarville en eau, comme la Seine à la question 48 :
- **eau** : la surface d'OSM, relation 1742700 ;
- **fond** : selon le § 7.6.4, le mouillage publié avec sa source ; sinon `# ESTIME`, avec sa méthode ;
- **portes** : les deux écluses de Tancarville ;
- **niveau** : le canal reste au niveau 13 (question 65 inchangée).

La relation était écartée par un choix d'outil : `[seine]` ne prend que le fleuve à marée. Lève l'exclusion **sans mettre le canal dans la marée du fleuve**. C'est un plan d'eau tenu (HBF-PLANS-0001, cote PM − 0,50 m à François Ier, question 68).

## À faire
1. **Base** : l'eau du canal dans `base_terre` / `base_fonds`, par une clé de région ou de fiche distincte de `[seine]`. Ses berges sont en côte. Le fond est réglé comme ci-dessus.
2. **Écluse Sud** : `HBF-PORTE-0006`, l'écluse Sud « Nouvelle Écluse » (way/82884771), dans la fiche `havre_bassins.toml`.
   - Même forme que HBF-PORTE-0005 : `entre = ["HBF-PLANS-0001", "mer"]`, segment en Lambert, source.
   - Si sa chambre n'est pas reliée au canal, inclus-la dans le `prolongement`.
   - `prolongement` et zone du plan restent sans recouvrement.
3. **Régénère** les MNT, dérivés et cellules des fenêtres qui couvrent le canal (au moins `base` et `base_seine_aval`).
   - Édition suivante pour chaque cellule changée, selon le § 7.8.1.
   - Deux passes aux mêmes octets.
   - Les autres fenêtres gardent leurs octets : donne les SHA-256 avant et après.
4. **Contrôle** :
   - le canal est en eau à la grille de 25 m, fond sous le plan d'eau, aucune maille de canal à la PM95 ;
   - les plans d'eau : ids, accès à une porte « mer », aucune eau dans deux plans ;
   - recette par zone des fenêtres changées.
5. **Ne lance pas la chaîne du monde** (`grilles`, `monde`, `donnees_moteur`, `paquet --monde`). L'orchestrateur la lance.
6. **Commite** sur `chantier/3D` :
   - identité : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer ;
   - message commençant par « Monde, travail en cours vers 0.29.0 — » ;
   - aucune mention d'outil ni Co-Authored-By ; pas de push.

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_canal_tancarville.md` en entier, terminé par les références. Il donne :
- les cellules et tuiles changées, avec leurs éditions ;
- le fond retenu et sa source ;
- ce qui n'est pas vérifié.

Réponse finale : quatre lignes.
