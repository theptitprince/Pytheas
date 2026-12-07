<!-- ETDEL © 2026 — tâche monde_zone_pdm_plans (agent monde_s57) -->
# Port 2000 : ramener la zone de PDM-PLANS-0001 dans l'emprise de la fiche

Tu travailles seul, sans personne pour te répondre : ne pose aucune question. Décide sur le défaut le plus fidèle et note tes choix dans le compte rendu. Ponytail ultra.

- **Copie :** `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D`, à sa tête au lancement.
- **Python :** `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, lancé depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **À lire :**
  - le diagnostic : `.claude\taches\journal\monde_masque_port2000.md` ;
  - dans `docs/30_monde.md` : le § 7.6.6 et les questions 65 et 68 ;
  - dans `config/zones/port_2000.toml` : les `[[plans_eau]]` (vers la ligne 1930) et `[emprise]`.

## Constat
La `zone` de PDM-PLANS-0001 (côté x = 604 788,60) sort de l'emprise de port_2000. Elle prend 3,78 ha d'eau de marée du maître le_havre : le bassin de la Manche, devant le poste transmanche. Elle isole aussi 1,24 ha (masque-001).

**Décision de l'orchestrateur, accordée avec la marée :** on corrige la donnée, pas l'outil.

## À faire
1. **Zone de PDM-PLANS-0001.** Ramène-la dans l'emprise de port_2000 : tous ses sommets dedans, à une tolérance d'arrondi près. Retire le morceau de terre seule de 825 m² (604 969–605 031 / 471 586–471 612). Pas de nouveau sommet inutile ; le commentaire de la fiche est mis à jour.
2. **Les autres zones.** Si PDM-PLANS-0002 ou PDM-PLANS-0003 sortent de l'emprise, même traitement (le diagnostic donne 0,02 ha de terre pour 0003). Ne touche pas aux plans de havre_bassins ni aux `prolongement`.
3. **Contrôle :**
   - aucune eau de port_2000 n'est retirée aux trois plans : surfaces d'eau avant et après ;
   - pas de recouvrement entre les plans ;
   - aucune eau de le_havre dans un plan PDM.
4. **Effets sur le maître et les cellules.** Si la zone découpe la couche `plans_eau` du maître (scission du 24/11/2026), refais la coupe et dis quels objets changent. Sinon, montre que les dérivés et la cellule XX5P2000 gardent leurs octets : derives et exporteur `--zone port_2000`, deux passes, SHA-256 avant et après. Si une cellule change, prends l'édition suivante (§ 7.8.1). Recette par zone de port_2000.
5. **Ne lance pas la chaîne du monde**, ne touche pas à `outils/monde_socle/maree_cours_eau.py` (il appartient à la marée) et ne régénère pas `maree/plans_eau.json`.
6. **Commite sur `chantier/3D`.**
   - Identité : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer.
   - Le message commence par « Monde, travail en cours vers 0.29.0 — ».
   - Aucune mention d'outil, aucun Co-Authored-By, pas de push.

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_zone_pdm_plans.md`, terminé par les références. Il donne le commit, les surfaces avant et après, les cellules changées ou non, et ce qui n'est pas vérifié. Réponse finale en quatre lignes.
