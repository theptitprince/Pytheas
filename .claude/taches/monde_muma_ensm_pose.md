Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D`, b421b84). Lis dans `docs/30_monde.md` l'alinéa « MuMa et ENSM au Havre » de l'« À faire » 0.29.0, le § 7.8.4 (« Remarquables ») et le § 7.9.4 ; le compte rendu `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_muma_ensm_modeles.md` ; les sorties validées par ETDEL dans `build/banque_neufs/` (`muma_le_havre.*`, `ensm_le_havre.*`, `catalogue_ajouts.json`).

## But (ETDEL, 18/11/2026 : « pas encore le MuMa ni l'ENSM ? ») : les poser dans le monde maintenant
Sans toucher au maître ni aux cellules (leur entrée au maître comme amers attend l'édition 4 du Havre) :
1. les deux modèles et leurs entrées dans la banque (`banque/remarquables/`, `banque/catalogue.json`) ;
2. posés au monde comme décor de l'habillage du Havre, au point, au cap et au pied de leur fiche (`build/banque_neufs/<nom>.json`), anneau « toujours » comme un amer, par le mécanisme qui pose déjà un modèle de la banque depuis la fiche (`[[habillage.portiques]]` ou voisin : lis `decor.py`, `monde.py`, et prends le plus petit chemin ; une clé nouvelle de `[habillage]` seulement si rien n'existe) ;
3. le bâti collé ne refait plus les emprises qu'ils remplacent (`cleabs` de leur fiche) : par `[terre.bati.exclus]` de `config/zones/le_havre.toml` ou ce que `bati.py` / `monde.py` lisent pour cela, avec le motif.
Fichiers : `banque/`, `config/zones/le_havre.toml` (sections `[habillage]` et `[terre.bati.exclus]` seulement), et `outils/monde_3d/` seulement si c'est indispensable (dis pourquoi). Le maître `maitres/le_havre/` ne change pas.

## Contrôles
`python -m outils.monde_3d.monde --tuile <la tuile de 15 de chacun> --controle` : les deux placements présents, à leur point au mm, au cap et à la cote de la fiche ; leurs emprises sans bâti collé ; les contrôles d'aujourd'hui passent (ouvrages, placements et décor de l'ancien découpage). Ne lance pas le monde entier : l'orchestrateur le fera. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. Aucun commit, aucun téléchargement.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_muma_ensm_pose.md`, 20 lignes au plus : lignes changées, sortie réelle des contrôles, douteux, références. Réponse finale : cinq lignes au plus.
