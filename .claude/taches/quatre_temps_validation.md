<!-- ETDEL © 2026 — tâche : validation indépendante de la loi MaK des quatre-temps et banc complet -->
# Validation indépendante : quatre-temps en mode combiné (loi MaK)

Tu es l'agent `validation` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\validation.md` ; lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, règle 1 ; `docs/10_physique.md` § 5.4, § 5.13 et l'« À faire » 0.30.0, l. 608). Tu es indépendant de l'agent `propulsion` : tu juges son travail, tu ne le reprends pas. Personne pour te répondre : décide et note tes choix.

**À valider** : Pytheas `chantier/quatre_temps_mak`, commit 101c4d0 (copie `D:\CLAUDE_CODE\_SIMU\chantiers\quatre_temps_mak`), sur ordre d'ETDEL du 23/11/2026. Programme de charge du mode combiné des cinq navires `pas_variable_dynamique` d'après MaK VM 43 C Propulsion 08.2012 § 2.4 (charge [0,10 ; 0,50 ESTIME ; 1,0] en 50 puis 180 s, urgence 0,018/s, décharge 30 s) et load control sans recul du pas (`pytheas/serveur/physique/machine.py`). Compte rendu de l'agent : `.claude\taches\journal\quatre_temps_mak.md` ; source de la loi : `.claude\taches\journal\mak_courbe_charge.md`.

## À faire
1. Vérifie, de façon indépendante (tes propres relevés, pas les siens), que la loi codée suit le tableau MaK (temps de 10 à 50 % puis de 50 à 100 %, urgence, descente), que le pas ne recule pas sur un coup de fouet Stop → En avant toute en mode combiné, et que le mode manœuvre, l'urgence et `loi_inversion` ne changent pas (comparaison au bit près avec `main` où c'est attendu). Regarde aussi Stop → Demi (15,7 → 24 s chez lui) : conséquence de la loi ou défaut ?
2. Critères du banc : l'agent signale `E4_10_DECHARGE_MIN_S` de 15 à 30 s ; décide toi-même s'il faut le changer et avec quelle source ; un essai du banc propre à la prise de charge du mode combiné si le banc n'en a pas (dans le style de E4-17 des deux-temps). Tu écris seulement dans `pytheas/banc_essais/` et `tests\` de la copie, jamais dans `pytheas/serveur/`.
3. Suite rapide (`-m "not lent"`) et empreintes (`tests\banc\test_empreintes.py`) sur la copie, puis **banc complet** : `python -m pytheas.banc_essais --complet --rapport --tracer --sortie enregistrements\rapports\banc_quatre_temps` (long : lance-le en arrière-plan, attends sa fin, rapporte durée et code de sortie). Comparer au dernier banc complet (`chantiers\deux_temps\enregistrements\rapports\banc_deux_temps\rapport_complet.md`, 17/11 : 257 essais, aucune non-conformité, 15 écarts consignés) : tout écart hors des cinq navires à pas variable est une régression à rapporter.

`D:\CLAUDE_CODE\_SIMU\Pytheas\.venv\Scripts\python.exe`, `PYTHONPATH` = la copie, `pytheas.__file__` contrôlé ; jamais `python` ni `py` nus. Aucun commit, pas de `git stash`, aucun téléchargement ; rien dans `Pytheas` ni les autres chantiers ni `_SIMU_ESSAI`.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\quatre_temps_validation.md`, 20 lignes au plus : verdict (conforme ou non, et sur quoi), relevés, critères changés et leur source, banc complet (essais, non-conformités, écarts), régressions, non vérifié, références en fin. Réponse finale : cinq lignes au plus.

## Références
Utilisés : journaux `quatre_temps_mak.md`, `mak_courbe_charge.md`, `deux_temps_validation.md`. Utiles : `docs/10_physique.md` § 5.13.
