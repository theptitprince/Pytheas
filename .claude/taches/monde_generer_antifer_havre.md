<!-- ETDEL © 2026 — tâche monde_generer_antifer_havre (agent monde_3d) -->
# Rejouer `generer --zone` sur Antifer et Le Havre

Tu tournes sans personne pour te répondre : ne pose aucune question. Choisis le défaut le plus fidèle et note tes choix dans le compte rendu. Ponytail ultra.

- **Copie :** `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D`, à sa tête au lancement. `build/` est stable : aucune chaîne ne tourne.
- **Python :** `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, lancé depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **À lire :**
  - `docs/30_monde.md` § 7.5.3 et § 7.8 (3D, bâti collé, placements) ;
  - le journal `.claude\taches\journal\monde_controle_bati.md` (correction 86f624e : `generer` n'a été confirmé que sur Port 2000).

## Échecs connus
- **Antifer :** le contrôle « objets du maître » ne connaît pas les 4 `SILTNK_P`, les bacs du terminal (gel 4 validé par ETDEL).
- **Le Havre :** « bâti collé : 28 fichiers pour 9 placements ». Le passage avait été lancé pendant que `build/` était réécrit ; c'est peut-être un faux échec.

## À faire
1. **Avant tout,** relève les SHA-256 de `build/monde/` (manifeste) et de `build/monde_3d/<zone>`.
2. **Le Havre.** Rejoue `python -m outils.monde_3d.generer --zone le_havre`.
   - S'il passe, dis-le et ne corrige rien.
   - S'il échoue encore, trouve la cause et corrige la plus petite chose, dans l'outil ou dans le contrôle, selon qui a tort.
3. **Antifer.** Rejoue `generer --zone antifer`. Pour les `SILTNK_P`, fais ce que l'outil fait déjà pour une classe voisine (bacs, réservoirs) :
   - soit un modèle de la banque ;
   - soit la classe déclarée sans 3D, avec sa raison.
   - Rien de reconstitué de mémoire : la forme vient du maître (emprise, hauteur sourcée) ou est marquée `# ESTIME` avec sa méthode.
4. **Deux passes aux mêmes octets** pour chaque zone. Dis si `build/monde_3d/<zone>` change, et pour quels fichiers.
5. **Port 2000.** Rejoue `generer --zone port_2000` : il doit rester aux mêmes octets.
6. **Ne lance pas la chaîne du monde** (`grilles`, `monde`, `donnees_moteur`, `paquet --monde`) : l'orchestrateur la lance. Ne touche ni aux maîtres ni aux fiches.
7. **Commite sur `chantier/3D`**, seulement si tu as changé du code ou une donnée versionnée.
   - Identité : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer.
   - Message commençant par « Monde, travail en cours vers 0.29.0 — ».
   - Aucune mention d'outil, aucun Co-Authored-By, pas de push.

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_generer_antifer_havre.md`, terminé par les références. Il donne :
- les causes ;
- les corrections et leurs commits ;
- les fichiers 3D changés ;
- s'il faut une chaîne ;
- ce qui n'est pas vérifié.

Réponse finale en quatre lignes.
