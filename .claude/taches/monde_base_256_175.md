Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D`, à partir de son dernier commit (78876e2, monde 36c2d18cc422 dans `build/`). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

À lire d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\` : `monde_manche_tuiles.md` (programme d'ETDEL), puis dans `journal\` : `monde_base_256_174.md`, `monde_plusieurs_bases.md`, `monde_raccord_256_174.md`, `monde_seine_eau_maree.md`, `monde_cellules_bases.md`, `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.5 (pyramide, base) et § 7.12.

## Tuile 9/256/175 : baie de Seine Est (Deauville, Trouville, Villerville, Cabourg, embouchure de la Dives), en base seule
La base, c'est les niveaux 9 et 11 : le niveau 11 le long des côtes, le 9 au large et dans les terres, sans villages ni bâti générique (§ 7.5.2). Pas de zone fine ici.

1. **Fenêtres de base.**
   - Dis quelles fenêtres couvrent déjà la tuile (`base` / XX3SEINE, `base_seine_aval`…) et ce qui manque.
   - Fais celles qui manquent comme `base_fecamp` et `base_dieppe` : pavage C2, transformateur exact, `[mentions]`, rang dans `[maitres]`, cellule en édition 1. `base` vient d'être refaite (c09ee43) : ne la change pas sans nécessité écrite.
   - Avant de produire, contrôle le masque de bord des dalles du RGE ALTI de 25 m (−99999, et −1000 à −50 m au rééchantillonnage) : il ne doit faire ni trou ni falaise dans le MNT.
   - Téléchargements : accord général d'ETDEL pour ce programme, sans compte ni connexion, chaque jeu au registre et licence vérifiée. Un jeu sous une licence qui n'est pas ouverte, tu ne le télécharges pas : tu le dis.
2. **`base_couture` plante sur une fenêtre sans sonde** (journal `monde_cellules_bases.md`) : corrige-le, puis passe la couture sur chaque bord commun d'une fenêtre neuve avec une fenêtre déjà faite.
3. **`base_bessin`** : `base_fonds` a changé depuis sa production (liseré, seuil de comblement). Rejoue-la dans le scratchpad et dis si son empreinte bouge. Ne la change pas : elle viendra avec la tuile 9/255/175.
4. **Monde.**
   - Ajoute les fenêtres à la zone qui convient, et les tuiles de 11 de la côte de la tuile à `config/monde.toml`.
   - Puis : `grilles`, `monde --tuile 9/256/175 … --controle` (il refait maintenant les voisines et contrôle les bords), `donnees_moteur --monde`, `recette --monde`, `paquet --monde`, preuve.
   - Deux passes aux mêmes octets, recette CONFORME, preuve passée, `monde --controle` au bout.
   - Les cellules déjà faites (maîtres, XX3SEINE, XX3FECAM, XX3DIEPP, XX3SAVAL) gardent leurs octets.
5. **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_256_175\` : la tuile vue de haut, la cellule neuve relue, trois vues au plus.

Ne touche pas à `docs/`. N'écris que dans ta copie, le scratchpad, `Monde\sources\telechargements\` (téléchargements) et le dossier des vues. Lance en avant-plan, sauf `monde` en entier ou tout lancement de plus de 10 min : celui-là en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus.

**Commit** sur `chantier/3D`, une fois les contrôles passés :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — tuile 9/256/175, baie de Seine Est, en base : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ;
- en-tête ETDEL sur tout fichier neuf ;
- aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_256_175.md`, 20 lignes au plus :
- les fenêtres, le masque du RGE ALTI, la couture ;
- `base_bessin` ;
- les cellules ;
- monde, recette, preuve ;
- ce que Fable devra regarder au raccord ;
- le commit.

Termine par les références. Réponse finale : cinq lignes.
