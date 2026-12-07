Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu contrôles le raccord de la tuile 9/253/174 (Cherbourg, la Hague) et tu le corriges s'il le faut. C'est un rôle étendu à Fable par ETDEL le 20/11/2026 (`D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_manche_tuiles.md`). Lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` et les règles des voies, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`. Tu es dans la **voie de l'extrême sud** : rangs 80 à 89, scratchpad `ext_sud\`.

Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\manche_ext_sud`, branche `chantier/manche_ext_sud`. L'orchestrateur y a fusionné `chantier/manche_sud` à c00c261 (tuile 9/254/174 et son raccord), et y a copié les MNT, les dérivés, les aperçus et les cellules de `base_val_de_saire`, `base_large_cosqueville` et `base_bessin`. Le monde de la copie n'est pas encore refait avec les deux tuiles. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Tu peux lire `chantiers\manche_sud` (monde 4025169802d7) pour comparer, sans jamais y écrire.

À lire d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `monde_base_253_174.md` (la tuile), `monde_base_254_174.md` et `monde_raccord_254_174.md` (la voisine Est et son raccord, qui liste ce qui est à reprendre au bord Ouest), `monde_raccord_254_175.md`, `monde_cours_eau_classement.md`, `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.5.1, 7.5.2, 7.6.4, 7.12.1 et les questions 56 et 60.

## Règle d'ETDEL (21/11/2026)
La côte et les fonds suivent la recette et les règles :
- trait de côte à la PM du coefficient 95 ;
- fonds du relevé de la carte (§ 7.4.2, § 7.6.4) ;
- mesures seulement là où la carte ne dit rien ;
- à défaut, une cote `# ESTIME` dite.

## 0. Monde des deux tuiles
Refais le monde de la copie avec les deux tuiles : `grilles --controle` (relance-le s'il s'arrête sur « fonds_25 change »), puis `monde --tuile 9/253/174 --tuile 9/254/174` et leurs tuiles de 11 `--controle`, `donnees_moteur --monde --controle`, `paquet --monde --controle`. Ce monde sert de base au contrôle.

## À contrôler
Au bord Est (1,40625° O) entre `base_hague` / `base_large_hague` et `base_val_de_saire` / `base_large_cosqueville`, au coin Sud-Est contre `base_douve`, et aux tuiles de 11 qui se touchent de part et d'autre :
- **Relief et fonds** aux niveaux 11 et 9 et dans `fonds_25` : aucune maille sans source. Trait de côte (il coupe le méridien vers 49,70263° N) et falaises continus d'une tuile à l'autre.
- **`terrain.glb`** : sans fente ni marche visible ; le contrôle des bords de `monde --controle` passe.
- **Coutures** (`base_couture`) : isobathes de XX3HAGUE, XX3LHAGU, XX3VSAIR et XX3LCOSQ jointives sur le méridien. Coutures à terre entre `base_hague` (9 sites des RAM) et `base_val_de_saire` (4 sites) : dans la tolérance de la règle (14,1 cm admis au raccord de 9/254/174), ou un défaut ?
- **Coin Sud-Est** : 1 cm entre 49,3823727° N (`base_hague`, arrondi au Sud) et 49,3823728° N (`base_val_de_saire`). Est-ce un liseré sans maille ou un défaut ?

Points relevés par l'agent de la tuile, à juger :
- **Fonds de la rade de Cherbourg** : ils viennent du seul MNT de façade. La passe de l'Est y est à 7,2 m sous le ZH, contre 4,3 m dans la Pub 191 ; le cercle d'évitage à 7,5 m pour 11 m dragués. La carte prime (§ 7.4.2, § 7.6.4). Relis la carte du SHOM de la collection d'ETDEL (06-StVaast-Granville et toute carte qui couvre la rade), en vues rangées dans `captures\monde_base_253_174\raccord\carte_shom\`. Juge, et corrige à la source si les sondes de la carte le disent (fiche de `base_hague`, relevé de la carte).
- **Estran le long de la digue Centrale** : il apparaît en îlots dans XX3HAGUE. Relevé réel des enrochements ou artefact du MNT ? La digue elle-même disparaît des grilles au 11 et au 9 (question 60 : défaut admis, ne corrige pas).
- **Classement** : le port militaire est simulé ; le bassin du Commerce et Chantereyne sont en décor (question 56). Vérifie les portes des bassins militaires sur la carte : si un bassin simulé est tenu par des portes, note-le pour un `[[plans_eau]]`.
- **Goury** : son niveau moyen est à 0,233 m IGN69, contre 0,639 m à Herqueville. Marche à terre ou en mer qui se voit ?

## À corriger, si c'est un défaut
- Fais la plus petite correction, à la source : fiche de `base_hague` ou de `base_large_hague`, outil de la base ou `grilles`. Ne retouche jamais une sortie.
- Une correction qui changerait les octets d'une fenêtre de la voie sud (`base_val_de_saire`, `base_large_cosqueville`, `base_bessin`, `base_douve`) ou d'une autre tuile, ou un outil commun lu par les autres voies, ne se fait pas ici. Décris-la, chiffre-la, et arrête-toi sur ce point.
- Rejoue ensuite la chaîne jusqu'au monde : deux passes aux mêmes octets, recette `--monde` CONFORME, preuve passée, `monde --controle` complet au bout, puis `paquet --monde --controle` à la même version.
- Ne touche ni aux maîtres du Havre, de Port 2000, d'Antifer et de l'estuaire, ni à leurs cellules, ni à `docs/`, ni à `outils/monde_socle/maree_*.py`.

Vues dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_253_174\raccord\` : trois au plus (dont la jointure sur le méridien et la rade avec les sondes de la carte).

N'écris que dans ta copie, le scratchpad (`ext_sud\`) et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus.

**Commit** sur `chantier/manche_ext_sud`, après le monde des deux tuiles, et même sans correction : `config/` et la fiche telles que la chaîne les laisse.
- Identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*`.
- Message en français, commençant par « Monde, travail en cours vers 0.29.0 — raccord de la tuile 9/253/174 : ».
- Aucune mention de l'outil de développement, aucune ligne Co-Authored-By.
- En-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord_253_174.md`, 16 lignes au plus : chaque point (cause, jugement, correction), monde, recette, preuve, commit. Termine par les références. Réponse finale : cinq lignes.
