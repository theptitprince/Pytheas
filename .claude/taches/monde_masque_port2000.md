<!-- ETDEL © 2026 — tâche monde_masque_port2000 (agent monde_socle, diagnostic) -->
# Port 2000 : 1,24 ha d'eau hors des plans d'eau (diagnostic, sans modification)

Tu tournes sans personne pour te répondre : ne pose aucune question. Ponytail ultra.

- **Copie :** `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D`. Tu n'y modifies rien, tu ne commites rien et tu ne lances pas la chaîne.
- **Python :** `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, lancé depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`. Tes scripts vont dans le dossier temporaire du système, pas dans la copie.
- **À lire :**
  - `docs/30_monde.md` § 7.6.6 (plans d'eau) et questions 68 à 70 ;
  - les journaux `.claude\taches\journal\monde_plans_eau_havre.md` et `monde_canal_tancarville.md` ;
  - `outils/monde_socle/maree_cours_eau.py` ;
  - `build/monde/plans_eau.json`.

## Constat de la marée
Le masque d'eau de port_2000 compte 1,24 ha d'eau qui n'appartient à aucun plan d'eau ni à la mer à marée, vers 604 844 / 471 664 (Lambert Manche).

## À faire
1. Retrouve la ou les taches d'eau en cause : surface, emprise, grille et niveau d'où vient le masque.
2. Dis ce que c'est, avec la source qui le montre (OSM, maître, S-57) : une darse, une forme de radoub, une souille, un artefact de contour.
3. Dis de quel côté elle doit aller, avec la raison :
   - un plan existant (lequel) ;
   - la mer à marée ;
   - la terre, s'il s'agit d'un artefact.
   Si ni la source ni la règle (§ 7.6.6, Q68) ne permet de trancher, dis-le.
4. Propose la correction la plus petite (fiche, maître ou outil) et nomme les fichiers qu'elle toucherait. Ne l'applique pas.

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_masque_port2000.md`, terminé par les références. Réponse finale en cinq lignes.
