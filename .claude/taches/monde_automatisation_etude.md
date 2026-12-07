<!-- ETDEL © 2026 — tâche monde_automatisation_etude (étude en lecture seule) -->
# Étude : une nouvelle tuile sans repasser par une IA

Tu tournes sans personne pour te répondre : ne pose aucune question. **Lecture seule** : tu n'écris que ton rapport, tu ne lances aucun calcul lourd et aucun outil qui écrit dans `build\` (une chaîne tourne sur le PC). Ponytail ultra : la plus petite chose qui supprime le plus de gestes.

## Demande d'ETDEL (25/11/2026)
- Ne plus avoir à repasser par une IA pour produire et recoller chaque nouvelle tuile de base.
- La marée et les portes de sas se posent dans une nouvelle tuile comme des objets, sans recoder.

## À lire
- **Code :** `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine`, en lecture seule. Outils : `outils/monde_s57/` (base_*, derives, exporteur, paquet), `outils/monde_3d/` (pyramide, grilles, monde, donnees_moteur), `outils/monde_socle/maree_*`, `outils/monde_recette/`.
- **Consignes :** `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` (§ 7.5, § 7.6, § 7.8, et les questions ouvertes).
- **Journaux** de `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` :
  - `monde_base_253_173.md`, `monde_raccord_253_173.md`, `monde_base_256_171.md`, `monde_raccord_256_171.md` ;
  - les autres `monde_base_*` et `monde_raccord_*` ;
  - `monde_fusion_seine.md`, `monde_fusion_hurd.md`, `monde_remarquables_estuaire.md`.
- **Fiches de base :** `config/zones/base_*.toml` et `config/monde.toml`.

## Ce qui est demandé
Pour la production d'une tuile de base et son raccord, classe chaque geste en trois catégories :
1. **Déjà mécanique, ou qui peut le devenir.** Donne la commande ou le contrôle qui le ferait. Le but est une commande unique « tuile z/x/y » avec ses contrôles.
2. **Qui demande encore un jugement aujourd'hui.** Exemples :
   - la fenêtre et ses sommets, le rang ;
   - le choix des sources ;
   - le classement des ports et des cours d'eau ;
   - les niveaux (ZH, PM95) ;
   - le raccord aux voisines ;
   - les écarts connus et leur admission ;
   - les mentions « À propos » ;
   - la fusion et la table des octets.
   Pour chacun, dis s'il peut devenir une règle écrite (donnée ou table), avec la règle proposée.
3. **Ce qui restera à décider par quelqu'un, et pourquoi.** Par exemple les validations d'ETDEL et les sources nouvelles.

Pour la marée et les portes, dis ce qu'il faut pour qu'une nouvelle tuile ou un nouveau port les reçoive par la donnée seule : fiche, plans_eau, `[[portes]]`, mats. Dis aussi ce qui est aujourd'hui codé en dur, et où (fichier, ligne).

Termine par une **proposition ordonnée** : les 3 à 5 plus petites étapes qui suppriment le plus de gestes. Pour chacune, donne les fichiers touchés et la preuve d'octets prévue (zones existantes inchangées).

## Rapport
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_automatisation_etude.md` :
- **40 lignes au plus**, références comprises, à la fin ;
- avec des chemins `fichier:ligne` pour tout ce qui est codé en dur.

Réponse finale en trois lignes.
