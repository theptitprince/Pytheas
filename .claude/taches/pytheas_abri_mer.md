ETDEL © 2026 — tâche : le serveur fournit le masque terre-mer d'un monde en tuiles (abri et teinte de la mer), voie B (24/11/2026)

## Constat (analyse du 23/11, à relire : `.claude\taches\journal\phileas_monde_reseau.md` point 7)
- La vue 3D calcule l'abri (fetch au navire, `Phileas/poste/vue3d/abri.gd`) d'après `zone.terres` du message « zone », et la teinte des fonds d'après la grille de cotes du message. Sur un monde (`_charger_monde`), `terres=()` est posé en dur (`pytheas/commun/zone.py` ~l.817) : mer du large partout, bassins compris. La grille de cotes du message est au pas de 5 120 m sur `manche` (`_pas_message`, `COTES_MESSAGE_MAX = 4000`, l.106, 699-704).
- `Zone.terres` alimente aussi `a_terre` et la grille radar : **ne pas** le remplir (la physique et le radar changeraient).
- Décision d'ETDEL (23/11/2026) : **voie B**, le serveur fournit une donnée dérivée de ses propres fonds (`BathymetrieNiveaux`), qui resservira quand le serveur aura sa houle et un fouillis radar avec fetch. Phileas l'affiche.

## But (part Pytheas de cette tâche)
Pour un monde au format 2 seulement, Pytheas produit au chargement de la zone, de façon déterministe, un fichier dérivé « mer » (masque terre-mer et cote des fonds pour la teinte), placé dans le paquet comme les autres fichiers secondaires et servi aux postes par le mécanisme `fichier` existant. Une tuile neuve du monde est prise au lancement suivant sans toucher au code.

## Contraintes de conception
- Source : les fonds que lit le serveur (`BathymetrieNiveaux`, mêmes grilles, même règle « à terre » : altitude au-dessus de la PM95, `cote_terre = zh − pm95`). Rien d'autre (pas de cellules S-57, pas de Monde).
- **Pas de 25 m**, et **terre par maximum** : une maille est terre si un échantillon fin quelconque y est terre, pour que digues et jetées (10 à 20 m de large) restent des terres et abritent.
- Cote pour la teinte : quantifiée (dis comment), suffisante pour la texture des fonds.
- Taille : l'emprise de `manche` fait 253 × 158 km et grandira jusqu'à Dunkerque et la côte anglaise. Choisis un découpage qui ne force pas un poste à télécharger tout le monde d'un bloc : par exemple **un fichier par tuile du niveau 9 ou 11 de l'index**, compressé ; donne les tailles. Le poste demandera seulement les morceaux autour du navire.
- Cache : refait seulement si la version du monde (`monde.json`) change ; écrit dans le dossier du monde au même titre que les rendus `carte\` (dis où ; `construire.ps1` exclut `carte\` de la copie, dis s'il faut exclure ce cache aussi).
- Anciennes zones (format 1) et zone `essai` : rien ne change, identiques au bit (message « zone », empreinte, rejeu).
- Le fichier ne doit **pas** entrer dans l'empreinte du rejeu s'il ne sert pas à la physique ; dis ce que tu as choisi.
- **Protocole** : un nouveau rôle de fichier ou un champ du message « zone » est un changement de protocole, propriété de l'orchestrateur des défauts. Écris d'abord la proposition de format (rôle, nom des fichiers, en-tête, compression, où il est annoncé dans le message « zone ») en tête de ton rapport, au plus court, et mets-la aussi dans `PROTOCOLE_RESEAU.md` et les exemples de protocole s'ils l'exigent ; l'orchestrateur la fera valider avant la fusion.

## Copie
`D:\CLAUDE_CODE\_SIMU\chantiers\abri_mer`, branche `chantier/abri_mer` (= main b25af53). Le `.venv` est installé en éditable vers `Pytheas\` : `PYTHONPATH` sur la copie, sans `-I`, vérifie `pytheas.__file__`. Monde : copie `Pytheas\monde\manche` dans `chantiers\abri_mer\monde\manche` (robocopy /MIR /XD carte ; version attendue 0136c6976848) ; **n'écris jamais dans `Pytheas\`**. Ports 47340/47341. Ne touche pas au radar (`capteurs/radar/`, un autre agent y travaille sur une autre branche). Pas de banc complet.

## Contrôles
1. Fichiers produits sur `manche` : nombre, tailles, durée de production au premier chargement et au suivant (cache).
2. Au Havre : les digues Nord et Sud, les quais et les bassins sont bien terre/eau dans le masque (image de contrôle dans `D:\CLAUDE_CODE\_SIMU\captures\abri_mer\`).
3. Déterminisme : deux productions identiques au bit.
4. Zone `essai` et message « zone » des anciennes zones : identiques au bit ; essais existants (protocole, zone, fonds) passent ; `rejouer derniere` identique.

## Commit
Sur `chantier/abri_mer` : identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message « Pytheas, travail en cours vers 0.29.0 — mer d'un monde : … » ; aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf. Pas de push, pas de fusion.

## Rapport
`.claude\taches\journal\pytheas_abri_mer.md`, 40 lignes au plus : proposition de format en tête, fichiers et lignes, tailles et durées, contrôles, commit, non vérifié ; références à la fin.
