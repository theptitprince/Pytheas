Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie nord**. Lis d'abord les règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`. Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_nord`, branche `chantier/manche_nord` (edb5bce = `chantier/3D` : les deux voies y sont fusionnées ; monde 1c1ef0a3d43e). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts de mesure : sous-dossier `nord\` de ton scratchpad.

À lire ensuite, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\` : `monde_manche_tuiles.md`, puis dans `journal\` : `monde_base_257_173.md`, `monde_raccord_257_173.md` (bord Sud et bande de 1°24' E), `monde_raccord_254_175.md` (barrière d'un cours d'eau en décor), `monde_cours_eau_classement.md`, `monde_seine.md` (tronçons T1 à T3, PK), `monde_seine_quais_inventaire.md`, `monde_base_extension_preparation.md`, `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.3.4, 7.5.2, 7.6.6 et 7.12.

## Règles d'ETDEL
- 21/11/2026 : la côte et les fonds suivent la recette et les règles : trait de côte à la PM du coefficient 95, fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.
- 22/11/2026 (§ 7.5.2) : la Seine n'est simulée que jusqu'au premier coude après Port-Jérôme, fin du tronçon T3, vers le PK 323 ; en amont, vers Rouen, elle est du décor (de l'eau qui suit la marée, sans fonds détaillés, ni courant, ni faces de contact), derrière une barrière invisible. La marée du fleuve (`fleuves.json`) s'arrête à 0,7037° E et n'est pas prolongée.

## 0. Point de départ
`build/monde` de ta copie est déjà à 1c1ef0a3d43e (copié de `chantiers\3D`, où le monde complet a été refait à edb5bce) : vérifie la version et la présence des MNT de base, puis rejoue `recette --monde` et la preuve. Ne rejoue pas `monde --controle` ici.

## 1. Barrière de la Seine à la fin du T3
`config/zones/base_seine_aval.toml`, `[eau.classement]`, déclare encore la Seine simulée jusqu'à 0,703125° E, sans barrière. C'est contraire à la règle du 22/11/2026.
- Lis la fin du T3 dans la définition des tronçons (journal `monde_seine.md` : abscisse 33 km, PK ≈ 356,4 − abscisse, « la première courbe » ; S16 Aizier au PK 323,5 à 324,4). Ne la prends pas de mémoire. Place la barrière de rive à rive en WGS84, sur le modèle des barrières existantes : la Seine est simulée en aval et en décor en amont.
- La modification de `base_seine_aval.toml` t'est permise ici, bien que la fenêtre soit de la tuile 9/256/174 : l'autre voie ne la touche pas. Elle doit laisser le monde aux mêmes octets (classement seul, comme au raccord de 9/254/175) ; sinon arrête-toi et dis-le.
- Si une zone fine (`seine_estuaire`, liste de tuiles de 15 et de 13 de `config/monde.toml`) dépasse la barrière, dis-le sans y toucher.

## 2. Tuile 9/257/174, en base seule
La tuile va de 0,703125° à 1,40625° E et de 49,3823727° à 49,8379824° N : le pays de Caux intérieur, la Seine de Caudebec à Rouen et au-delà. Pas de côte de mer.
- **Couverture** : `base_dieppe` couvre déjà la tuile au nord de 49°45' N jusqu'à 1°24' E. Manquent : tout le sud de 49°45' N, et la bande de 1°24' E à 1,40625° E entre 49,75° et 49,838° N (raccord de 9/257/173). Couvre-les par des fenêtres bornées sur la tuile, comme `base_mers` et `base_saint_lo`, aux rangs 23, puis 24, de ta voie. Elles doivent être jointives avec `base_seine_aval`, `base_risle`, `base_dieppe` et `base_mers`, sans recouvrement : `grilles._bases` s'arrête sur un chevauchement. Applique le transformateur exact et les `[mentions]`. Fenêtre toute à terre : pas de cellule ; fenêtre avec de l'eau : sa cellule en édition 1.
- **Seine en amont de 0,703125° E** : interdit d'étendre `[seine].eau` dans `config/region_manche.toml`. `maree_fleuve.py` et les fenêtres existantes la lisent, et la marée du fleuve ne se prolonge pas. Les surfaces d'eau du fleuve en amont vont dans la fiche neuve (`[eau].rivieres` ou l'équivalent que `base_terre` sait lire), d'un seul tenant avec la Seine de `base_seine_aval` au méridien 0,703125° E. Si l'outil ne sait pas le faire sans changer d'octets ailleurs, arrête-toi et dis-le. Mesure où le fleuve coupe le bord Sud de la tuile (49,3824° N, boucles d'Elbeuf). Une fenêtre bornée sur la tuile s'arrête à son bord.
- **Marée** : `maree/PM95.f32` et `ZH.f32` ont une valeur sur toute la tuile. Mesuré par l'orchestrateur : PM95 de 3,0 à 3,2 m NM de Caudebec à Rouen, ZH −4,99 m, extrapolés au-delà de 0,7037° E, pas mesurés. Dis ce que `base_fonds` en fait sur le fleuve et ses berges (terre relevée, eau rabaissée). Dis aussi si le fond du fleuve vient bien du MNT de façade du SHOM, qui le couvre jusqu'à Rouen. Le décor n'a pas de fonds détaillés, mais aucune maille ne doit rester sans source.
- **Classement** (§ 7.5.2) : la Seine de la tuile en décor (règle du 22/11/2026, rien à chercher). Pour les affluents et les ports de la tuile (Caudebec, Duclair, Rouen, Cailly, Austreberthe, Robec…), écris seulement dans `[eau.classement]` de la fiche neuve qu'ils sont en décor ou à terre. Chacun ne porte une barrière que s'il est en eau dans la base, donc plus large que 50 m.
- **Tuiles de 11** : la tuile n'a pas de côte. Défaut : entre au niveau 11 chaque tuile de 11 que traverse la Seine en eau. Au niveau 9, la majorité de 200 m l'effacerait, comme le canal de Caen pour 1022/701. Les autres restent au 9. Dis lesquelles et leur surface d'eau.
- **Mailles sans source** : aucune ne doit rester.
- **Cellules** : la cellule neuve, s'il y en a une, en édition 1. XX3SAVAL, XX3DIEPP, XX3MERSB et les autres ne changent que pour une raison dite.
- **Monde** : lignes de ta voie seulement dans `config/monde.toml` (rangs, fenêtres en fin de liste `base`, tuiles de 11 et de 9, commentaires datés). Ensuite :
  1. `grilles --controle` (le premier lancement s'arrête sur « fonds_25 change » quand une fenêtre entre : relance-le) ;
  2. `monde --tuile 9/257/174 [--tuile 11/…] --controle` (la palette du sol se mesure sur une emprise fixe depuis 1cdfa23) ;
  3. `donnees_moteur --monde --controle`, `paquet --monde --controle`, `recette --monde`, preuve, `monde --controle` ;
  4. `paquet --monde --controle` de nouveau, à la même version.

  Attendu : deux passes aux mêmes octets, recette CONFORME, preuve passée.
- **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_257_174\`, trois au plus : la tuile vue de haut, la Seine et sa barrière du T3, la cellule ou la jointure des fenêtres.

N'écris que dans ta copie, ton scratchpad, `Monde\sources\telechargements\` (téléchargements sans compte, au registre, licence ouverte, sous-dossier propre au jeu, après avoir vérifié qu'il n'y est pas déjà) et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus (la voie sud travaille dans `chantiers\manche_sud`). Ne touche ni à `outils/monde_socle/maree_*.py`, ni à `docs/`, ni au suivi.

**Commits** sur `chantier/manche_nord`, un pour la barrière du T3, un pour la tuile :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_257_174.md`, 20 lignes au plus, dans cet ordre :
- point de départ ;
- barrière du T3 ;
- fenêtres, couverture et cellules ;
- Seine en amont : eau, PM95, fonds ;
- classement ;
- tuiles de 11 ;
- mailles sans source ;
- outils communs, fichier par fichier ;
- monde, recette, preuve ;
- ce que Fable devra regarder au raccord ;
- les commits.

Termine par les références. Réponse finale : cinq lignes.
