<!-- ETDEL © 2026 — tâche : programme de charge du mode combiné des quatre-temps d'après le guide MaK VM 43 C (2012) -->
# Quatre-temps en mode combiné : programme de charge MaK

Tu es l'agent `propulsion` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\propulsion.md` ; lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, règles 1, 5, 7, 9 ; `docs/10_physique.md` § 5.4 et l'« À faire » 0.30.0, l. 608, qui contient toutes les décisions). Personne pour te répondre : décide et note tes choix.

**Ordre d'ETDEL (23/11/2026)** : « Oui, code-la ». Loi lue par l'agent propulsion dans le guide MaK VM 43 C Propulsion, édition 08.2012, § 2.4 (journal `.claude\taches\journal\mak_courbe_charge.md`) : en combinateur, prise de charge 1→2 (≈ 5 → ≈ 52 %) en 50 s, 2→5 (→ 100 %) en 180 s ; urgence 1→5 en 50 s ; descente 30 s (urgence 10 s). Proposée : `programme_charge_fractions = [0.10, 0.50, 1.0]`, durées 50 et 180 s, pente d'urgence 0,018/s (palier 0,50 ESTIME, lu sur l'étiquette du point, ± 5 %).

## À faire
1. Remplace le programme de charge du mode combiné (aujourd'hui 60 → 100 % en 450 s) par cette loi pour les navires `[machine.dynamique] type = "pas_variable_dynamique"` : `ferry_eflexer`, `ferry_barfleur`, `ferry_cote_d_opale`, `ferry_pride_of_kent`, `roulier_coraggio` (fiches, avec la source « MaK VM 43 C Propulsion 08.2012 § 2.4 » et `# ESTIME` sur le palier). Décisions déjà prises (doc 10 l. 608), à appliquer : une seule rampe (moteur préchauffé) ; déclenchement automatique de l'urgence gardé ; **recul du pas sur un coup de fouet Stop → En avant toute corrigé** (le pas ne recule pas : le « load control » retient la montée du levier) ; descente à 30 s si le modèle sépare la descente normale de l'urgence, sinon dis ce que tu gardes ; mode manœuvre et `loi_inversion` inchangés. Plus petit changement dans le code de la machine (contrat des modules : état dans `EtatNavire`, fonctions pures). Aucun coefficient publié touché.
2. Relevé avant/après des temps du mode combiné (script `tests\releve_quatre_temps.py` de `chantiers\quatre_temps`, à recopier dans ta copie, non suivi) : de Stop à chaque cran, coup de fouet, poussée à 15 s, 95 % de la poussée d'En avant toute.
3. Tests : ceux de la machine dans `D:\CLAUDE_CODE\_SIMU\Pytheas\tests\propulsion\` ; ajoute un test de la nouvelle loi et du non-recul du pas dans `tests\propulsion\` de ta copie (non suivi). Suite rapide `-m "not lent"` ; empreintes du banc (`tests\banc\test_empreintes.py`) : J1 à régime établi doit rester identique pour tous ; dis tout écart.

## Copie de travail, la seule où tu écris
`D:\CLAUDE_CODE\_SIMU\chantiers\quatre_temps_mak` (Pytheas, branche `chantier/quatre_temps_mak`, depuis `main` bdd9e24). `tests\` n'est pas suivi : recopie dans la copie ceux de `Pytheas\tests\` dont tu as besoin. `D:\CLAUDE_CODE\_SIMU\Pytheas\.venv\Scripts\python.exe`, `PYTHONPATH` = la copie, `pytheas.__file__` contrôlé ; jamais `python` ni `py` nus. Aucun commit, pas de `git stash`, aucun téléchargement ; ne touche ni `Pytheas`, ni les autres chantiers, ni `_SIMU_ESSAI`. Liens durs `.glb`/`manifeste.json` : jamais réécrits.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\quatre_temps_mak.md`, 20 lignes au plus : fichiers et lignes changés, relevé avant/après, tests et empreintes, choix faits, non vérifié, références en fin. Réponse finale : cinq lignes au plus. Une validation indépendante (agent `validation`) suivra.

## Références
Utilisés : journaux `mak_courbe_charge.md`, `quatre_temps_releve.md` ; `docs/10_physique.md` § 5.4. Utiles : journaux `deux_temps_constructeur.md`, `deux_temps_validation.md` (même démarche).
