Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie sud**. Lis d'abord les règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`. Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_sud`, branche `chantier/manche_sud` (edb5bce = `chantier/3D` : les deux voies y sont fusionnées ; monde 1c1ef0a3d43e). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts de mesure : sous-dossier `sud\` de ton scratchpad.

À lire ensuite, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\` : `monde_manche_tuiles.md`, puis dans `journal\` : `monde_base_254_175.md`, `monde_raccord_254_175.md`, `monde_base_257_173.md` (fenêtres bornées sur la tuile), `monde_cours_eau_classement.md`, `monde_base_bessin.md` (pavage du pilote), `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.5.2 et § 7.12.

## Règle d'ETDEL (21/11/2026)
La côte et les fonds suivent la recette et les règles : trait de côte à la PM du coefficient 95, fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.

## 0. Point de départ
`build/monde` de ta copie est déjà à 1c1ef0a3d43e (copié de `chantiers\3D`, où le monde complet a été refait à edb5bce) : vérifie la version et la présence des MNT de base, puis rejoue `recette --monde` et la preuve. Ne rejoue pas `monde --controle` ici.

## 1. Tuile 9/254/174, en base seule
La tuile va de 1,40625° à 0,703125° O et de 49,3823727° à 49,8379824° N. Elle porte Grandcamp, Utah, Saint-Vaast-la-Hougue, Barfleur et la pointe de Gatteville, la côte Nord du Cotentin jusqu'à 1,40625° O, et le large.
- **Couverture** : à l'est de 1,3° O, `base_bessin` (au sud de 49°45' N) et `base_large_barfleur` (au nord) couvrent déjà la tuile. Il manque la bande de 1,40625° O à 1,3° O, de 49,3824° N (borne Nord de `base_douve`) au bord Nord de la tuile. Elle porte une côte et de la mer.
- **Fiches pilotes** : ne prends pas `base_cherbourg` ni `base_large_cherbourg` telles quelles. `base_cherbourg` descend à 49,333° N et recouvre `base_douve`, et `grilles._bases` s'arrête sur un chevauchement. Les deux débordent aussi des tuiles du monde.
- **Fenêtres neuves** : fais une ou deux fenêtres bornées sur la tuile, comme `base_mers` et `base_large_dieppe` (coupure à 49°45' N si elle suit le pavage), aux rangs 15, puis 16, de ta voie. Elles doivent être jointives avec `base_douve`, `base_bessin` et `base_large_barfleur`, sans recouvrement. Applique le transformateur exact et les `[mentions]`. Chaque fenêtre avec de l'eau a sa cellule en édition 1.
- **Cours d'eau et ports** (§ 7.5.2) : Grandcamp, Saint-Vaast-la-Hougue, Barfleur, la Sinope, la Saire. Classe chacun : simulé si des navires de commerce de 50 m y ont un poste à quai accessible, d'après la carte, les instructions nautiques ou le site du port (source citée) ; sinon décor, derrière une barrière invisible écrite en WGS84 dans la fiche. **Barfleur se tranche ici** (laissé en décor par 9/254/175 en attendant). Un bassin simulé tenu par une écluse ou des portes : note-le pour un `[[plans_eau]]` (ne touche pas aux outils de marée).
- **Isigny, la Vire et l'Aure** : ne les touche pas. Leur classement en décor attend la confirmation d'ETDEL.
- **Tuiles de 11** : chaque tuile de 11 côtière de 254/174 entre dans `config/monde.toml`. Dis lesquelles et pourquoi (côte, surface d'eau, distance à la terre des tuiles de mer gardées au 9, mêmes critères que 11/1026/695 et 11/1029/694).
- **Mailles sans source** : aucune ne doit rester ; sinon dis d'où elles viendront.
- **Cellules** : XX3BESIN, XX3LBARF et les autres ne changent que pour une raison dite.
- **Monde** : lignes de ta voie seulement dans `config/monde.toml` (rangs, fenêtres en fin de liste `base`, tuiles de 11 et de 9, commentaires datés). Ensuite :
  1. `grilles --controle` (le premier lancement s'arrête sur « fonds_25 change » quand une fenêtre entre : relance-le) ;
  2. `monde --tuile 9/254/174 [--tuile 11/…] --controle` (la palette du sol se mesure sur une emprise fixe depuis 1cdfa23) ;
  3. `donnees_moteur --monde --controle`, `paquet --monde --controle`, `recette --monde`, preuve, `monde --controle` ;
  4. `paquet --monde --controle` de nouveau, à la même version.

  Attendu : deux passes aux mêmes octets, recette CONFORME, preuve passée.
- **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_254_174\`, trois au plus : la tuile vue de haut, la cellule neuve relue, la jointure des cellules.

N'écris que dans ta copie, ton scratchpad, `Monde\sources\telechargements\` (téléchargements sans compte, au registre, licence ouverte, sous-dossier propre au jeu, après avoir vérifié qu'il n'y est pas déjà) et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus (la voie nord travaille dans `chantiers\manche_nord`). Ne touche ni à `outils/monde_socle/maree_*.py`, ni à `docs/`, ni au suivi.

**Commit** sur `chantier/manche_sud` :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — tuile 9/254/174 » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_254_174.md`, 20 lignes au plus, dans cet ordre :
- point de départ ;
- fenêtres, couverture et cellules ;
- cours d'eau et ports, Barfleur compris ;
- tuiles de 11 ;
- mailles sans source ;
- outils communs, fichier par fichier ;
- monde, recette, preuve ;
- ce que Fable devra regarder au raccord ;
- le commit.

Termine par les références. Réponse finale : cinq lignes.
