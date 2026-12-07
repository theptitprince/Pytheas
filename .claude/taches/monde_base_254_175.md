Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie sud**. Lis d'abord les règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`. Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_sud`, branche `chantier/manche_sud` (653b054 = `chantier/3D` : ta tuile 9/255/174 et la marée de la Seine y sont fusionnées ; monde b130728eaee3). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

À lire ensuite, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\` : `monde_manche_tuiles.md`, puis dans `journal\` : `monde_base_255_174.md`, `monde_raccord_255_174.md` (le remède à faire en tête), `monde_base_bessin.md` (pilote : pavage de `base_bessin`, § 3.2 chiffrage du transformateur exact), `monde_cours_eau_classement.md`, `monde_base_256_173.md` (défaut de lecture de la recette au bord du monde), `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.5.2 et § 7.12.

## Règle d'ETDEL (21/11/2026)
La côte et les fonds suivent la recette et les règles : trait de côte à la PM du coefficient 95, fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.

## 0. Point de départ
Ta copie n'a pas encore de monde construit à 653b054 : copie `build/monde` depuis `D:\CLAUDE_CODE\_SIMU\chantiers\3D\build\monde` (robocopy ; le code 1 veut dire « copié ») et vérifie qu'il est à b130728eaee3. Rejoue `recette --monde` et la preuve. Ne rejoue pas `monde --controle` ici : il vient de passer dans `chantier/3D` sur ce même monde.

## 1. `base_bessin` au transformateur exact (avant la tuile)
Remède du raccord de 9/255/174, autorisé ici bien qu'il change une fenêtre existante (`base_bessin` est dans ta voie, l'autre ne la lit pas) : `transformateur_exact = true` dans `[mnt]` de `config/zones/base_bessin.toml`, puis la chaîne de la fenêtre (`base_fonds`, `derives`, `exporteur`). Chiffre ce qui change (MNT : médiane, p99, maximum, lieu ; XX3BESIN en édition 2). Attendu : couture `base_large_barfleur`/`base_bessin` à écart nul et isobathes à 0,00 m, comme avec `base_fecamp` ; dis aussi ce que devient la couture `base`/`base_bessin` (0,11 m au bord aujourd'hui) et `base_caen`/`base_bessin`. Les grilles et `terrain.glb` de 9/255/175, 9/255/174, 11/1020/700 et 11/1021/700 changeront : c'est attendu, dis-le.

## 2. Tuile 9/254/175, en base seule
Côte de l'ouest du Bessin, baie des Veys, côte Est du Cotentin jusqu'à Barfleur, et le large. 
- **Fenêtres** : dis lesquelles couvrent déjà la tuile (`base_bessin`, `base_large_barfleur`) et ce qui manque. S'il manque, entre la fenêtre la plus proche du pavage du pilote (`base_cherbourg`, `base_large_cherbourg` : fiches pilotes non validées) ou une fenêtre bornée sur la tuile, sur le modèle de `base_large_barfleur` (refaite si la chaîne a changé, chiffrée) : pavage C2, transformateur exact, `[mentions]`, prochain rang de ta voie (13), cellule en édition 1. Une fiche pilote dont la carte dépasse les tuiles du monde peut faire échouer la recette par le défaut de lecture au bord (journal `monde_base_256_173`) : préfère alors une fenêtre bornée sur la tuile, comme la voie nord.
- **Cours d'eau** (§ 7.5.2) : la Vire, la Douve, la Taute, Isigny, Carentan, Grandcamp, Saint-Vaast-la-Hougue, Barfleur. Classe chacun : simulé si des navires de commerce de 50 m y naviguent (source citée), sinon décor derrière une barrière invisible, écrite en WGS84 dans la fiche comme les autres. Un bassin simulé tenu par une écluse : note-le pour un `[[plans_eau]]` (ne touche pas aux outils de marée).
- **Tuiles de 11** : chaque tuile de 11 côtière de 254/175 entre dans `config/monde.toml` ; dis lesquelles et pourquoi.
- **Mailles sans source** : aucune ne doit rester ; sinon dis d'où elles viendront.
- **Cellules** : XX3SEINE, XX3LBARF, XX3PCAEN et les autres ne changent que pour une raison dite.
- **Monde** : lignes de ta voie seulement dans `config/monde.toml`. Puis `grilles --controle` (le premier lancement s'arrête sur « fonds_25 change » quand une fenêtre entre : relance-le), `monde --tuile 9/254/175 [--tuile 11/…] --controle`, `donnees_moteur --monde --controle`, `paquet --monde --controle`, `recette --monde`, preuve. Deux passes aux mêmes octets, recette CONFORME, preuve passée, `monde --controle` au bout.
- **Si la recette échoue seulement par le défaut de lecture au bord du monde** (mailles hors des tuiles de 9) : ne touche pas à `recette.py` (outil commun, corrigé à part dans `chantier/3D`) ; arrête-toi avant le commit de la tuile et dis-le.
- **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_254_175\` : la tuile vue de haut, la cellule neuve (ou XX3BESIN éd. 2) relue, la jointure des cellules. Trois vues au plus.

N'écris que dans ta copie, le scratchpad, `Monde\sources\telechargements\` (téléchargements sans compte, au registre, licence ouverte) et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus (l'autre voie travaille dans `chantiers\manche_nord`).

**Commits** sur `chantier/manche_sud`, un pour `base_bessin`, un pour la tuile :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_254_175.md`, 20 lignes au plus : point de départ ; `base_bessin` (ce qui change, coutures) ; fenêtres et cellule de la tuile ; cours d'eau ; tuiles de 11 ; mailles sans source ; outils communs ; monde, recette, preuve ; ce que Fable devra regarder au raccord ; les commits. Termine par les références. Réponse finale : cinq lignes.
