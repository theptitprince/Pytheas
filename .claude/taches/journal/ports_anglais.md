<!-- ETDEL © 2026 — journal ports_anglais (agent monde_socle) -->
# ports_anglais : fait, lancé une fois le 01/12/2026

- Changement : `outils/monde_socle/maree_reelle.py` : `PORTS_ANGLAIS` (10 ports, position OSM citée), `lire_nm_odn` (marégraphes des fiches, union contrôlée), `ports_anglais`, calcul des niveaux factorisé dans `lieu()` (ports RAM et anglais), écriture de `ports.json` triée par x ; `DISTANCE_MAX` appliqué aux deux, écartés listés à l'impression.
- Nouveaux champs par port : `source_niveaux` ("RAM" ou "modèle"), `source_position` (anglais), `nm_odn_m` (marégraphes, à part du NM du modèle). Pas de comparaison aux RAM pour les anglais (ils ne sont pas dans `ports`, donc ni tableaux ni écarts RAM changés).
- Liste : Douvres, Folkestone, Rye Harbour, Newhaven, Shoreham, Littlehampton, Portsmouth, Southampton, Cowes, Poole + marégraphes Brighton Marina, Hastings Pier, Sandown Pier, Arun Platform, Lymington, Swanage Pier (Lymington et Brighton Marina ne sont pas redoublés). Brighton (ville) = Brighton Marina. Positions ESTIME : objet portuaire OSM tient lieu du port (pas d'UKHO ni d'autorité sous la main) ; Southampton/Portsmouth : marinas Ocean Village et Gunwharf Quays. Southampton Water et Portsmouth Harbour seront probablement à plus de 3 km de la mer du modèle : à voir au lancement.
- Lecteurs : seul `pytheas/commun/maree.py:decalage_pm` lit `ports.json`, par nom, `decalage_pm_*_s` ; champs en plus sans effet, ordre sans effet. Phileas : aucune lecture trouvée par grep.
- Lancement (un seul, rc 0) : 107 ports dont 16 anglais, tous à moins de 2,5 km de la mer du modèle : aucun anglais écarté par `DISTANCE_MAX` (Poole le plus loin, 2460 m). Écartés (français, comme avant) : Lézardrieux, Tréguier, Morlaix (écluse), Landerneau. Les 91 entrées françaises sont identiques (hors `source_niveaux`) ; l'ordre change (tri par x commun). `git status` : seul `maree/ports.json`.
- Poole : décalages ME -13870 s, VE +16500 s : écart de repli au-delà de la demi-période, que `decalage_pm` ramène (comme Antifer). Southampton et Portsmouth restent dans le modèle (437 et 969 m).
- Commits : 27f7a65 (code), 0f37d49 (ports.json). Non vérifié : rapports `build/rapports` régénérés dans la copie, hors git.

Références : docs/30_monde.md § 7.7, § 7.12.1 ; `.claude/taches/ports_anglais.md`, `monde_cadre_30_11.md` ; Pytheas `commun/maree.py`.
