Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie nord**. Lis d'abord les règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` (cinq voies maintenant : la tienne s'arrête à cette tuile ; 9/258/172 est à la voie de l'extrême nord, `chantiers\manche_ext_nord`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_nord`, branche `chantier/manche_nord` (edb5bce ; monde 1c1ef0a3d43e ; la tuile 9/257/174 a été abandonnée sur l'ordre d'ETDEL sans rien laisser dans la copie). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts de mesure : sous-dossier `nord\` de ton scratchpad.

À lire ensuite, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\` : `monde_manche_tuiles.md`, puis dans `journal\` : `monde_base_257_173.md`, `monde_raccord_257_173.md` (le bord Est, écrit pour cette tuile), `monde_seine.md` (tronçons T1 à T3, PK), `monde_seine_quais_inventaire.md`, `monde_cours_eau_classement.md`, `monde_raccord_254_175.md` (classement d'un petit port), `monde_base_extension_preparation.md` (pavage E2, E3), `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.5.2 et § 7.12.

## Règle d'ETDEL (21/11/2026)
La côte et les fonds suivent la recette et les règles : trait de côte à la PM du coefficient 95, fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.

## 0. Point de départ
Vérifie que l'arbre est propre, que `build/monde` est à 1c1ef0a3d43e et que les MNT de base sont présents. Si `build/monde` n'y est pas, recopie-le depuis `D:\CLAUDE_CODE\_SIMU\chantiers\3D\build\monde` (robocopy ; code 1 = copié). Rejoue `recette --monde` et la preuve. Ne rejoue pas `monde --controle` ici.

## 1. Barrière de la Seine à la fin du T3 (avant la tuile)
ETDEL, 22/11/2026 (§ 7.5.2) : la Seine n'est simulée que jusqu'au premier coude après Port-Jérôme, fin du tronçon T3, vers le PK 323. En amont, elle est du décor, derrière une barrière invisible. `config/zones/base_seine_aval.toml`, `[eau.classement]`, la déclare encore simulée jusqu'à 0,703125° E, sans barrière.
- Lis la fin du T3 dans le journal `monde_seine.md` : abscisse 33 km, PK ≈ 356,4 − abscisse, « la première courbe » ; S16 Aizier au PK 323,5 à 324,4. Ne la prends pas de mémoire.
- Pose la barrière de rive à rive, en WGS84, sur le modèle des barrières existantes.
- Cette modification de `base_seine_aval.toml` t'est permise ici, bien que la fenêtre soit de la tuile 9/256/174. Elle doit laisser le monde aux mêmes octets (classement seul) ; sinon arrête-toi et dis-le.
- Si une tuile de 15 ou de 13 de `seine_estuaire` dépasse la barrière, dis-le sans y toucher.
- Commit à part, avant la tuile : « Monde, travail en cours vers 0.29.0 — barrière de la Seine à la fin du T3 : … ».

## 2. Tuile 9/258/173, en base seule
La tuile va de 1,40625° à 2,109375° E et de 49,8379824° à 50,2893393° N. Elle porte Ault, Cayeux, le Hourdel, la baie de Somme avec Saint-Valery-sur-Somme et Le Crotoy, Abbeville, et le large.
- **Couverture** : aucune fenêtre ne la couvre. À l'ouest, `base_mers` (1,4° à 1,40625° E, au sud de 50°15' N) et `base_large_dieppe` s'arrêtent à son bord.
- **Fiches pilotes** : `base_somme` (1,4° à 2,3° E, 49,75° à 50,25° N) recouvre `base_mers`, et `grilles._bases` s'arrête sur un chevauchement. Elle déborde aussi au sud (9/258/174, que personne ne fait) et à l'est. `base_boulogne` empiète sur 9/258/172, qui est à l'autre voie.
- **Fenêtres neuves** : fais des fenêtres bornées sur la tuile, sur le modèle de `base_mers`, `base_large_dieppe` et `base_saint_lo`.
  - Bornes : 1,40625° à 2,109375° E, de 49,8379824° N à 50,2893393° N. Coupe à 50°15' N si tu suis le pavage.
  - Rangs : 23, puis 24, de ta voie.
  - Jointives avec `base_mers` et `base_large_dieppe`, sans recouvrement ; transformateur exact ; `[mentions]`.
  - Chaque fenêtre avec de l'eau a sa cellule en édition 1.
  - Le raccord de 9/257/173 liste ce qu'il faut vérifier au bord Ouest : le bout de côte à 50,081332° N, dix bouts d'isobathe de XX3MERSB (0, 2, 5 et 10 m), le seul site RAM « Le Tréport » de `base_mers` pour une terre égale au bit. Les grilles de 9/257/173, 11/1031/693 et 11/1031/694 changent à leur dernier rang : c'est attendu, chiffre-le.
- **Baie de Somme** : la baie découvre presque entière. Applique le relevé de la carte et la règle de l'estran (§ 7.4.2, § 7.6.4) et dis d'où vient chaque partie du fond. Pas de maille sans source.
- **Cours d'eau et ports** (§ 7.5.2) : la Somme et le canal maritime jusqu'à Abbeville, Saint-Valery-sur-Somme, Le Crotoy, le Hourdel, la Maye. Classe chacun : simulé si des navires de commerce de 50 m y ont un poste à quai accessible, d'après la carte, les instructions nautiques (Pub 191) ou le site du port (source citée) ; sinon décor, derrière une barrière invisible en WGS84 dans la fiche. En cas de désaccord entre les sources, la source d'aujourd'hui prime, comme pour Isigny et Saint-Valery-en-Caux (question 56). Un bassin simulé tenu par une écluse : note-le pour un `[[plans_eau]]`.
- **Tuiles de 11** : chaque tuile de 11 côtière de 258/173 entre dans `config/monde.toml`. Dis lesquelles et pourquoi, avec les mêmes critères que 11/1029/694 et 11/1031/695.
- **Cellules** : XX3MERSB, XX3LDIEP, XX3DIEPP et les autres ne changent que pour une raison dite.
- **Monde** : lignes de ta voie seulement dans `config/monde.toml` (rangs, fenêtres en fin de liste `base`, tuiles de 11 et de 9, commentaires datés). Ensuite :
  1. `grilles --controle` (le premier lancement s'arrête sur « fonds_25 change » quand une fenêtre entre : relance-le) ;
  2. `monde --tuile 9/258/173 [--tuile 11/…] --controle` ;
  3. `donnees_moteur --monde --controle`, `paquet --monde --controle`, `recette --monde`, preuve, `monde --controle` ;
  4. `paquet --monde --controle` de nouveau, à la même version.

  Attendu : deux passes aux mêmes octets, recette CONFORME, preuve passée.
- **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_258_173\`, trois au plus : la tuile vue de haut, la cellule neuve relue, la jointure des cellules au bord Ouest.

N'écris que dans ta copie, ton scratchpad, `Monde\sources\telechargements\` (téléchargements sans compte, au registre, licence ouverte, sous-dossier propre au jeu, après avoir vérifié qu'il n'y est pas déjà) et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus (d'autres voies travaillent dans `manche_sud`, `manche_large`, `manche_ext_nord` et `manche_ext_sud`). Ne touche ni à `outils/monde_socle/maree_*.py`, ni à `docs/`, ni au suivi.

**Commit** sur `chantier/manche_nord` :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — tuile 9/258/173 » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_258_173.md`, 20 lignes au plus, dans cet ordre :
- point de départ ;
- barrière du T3 ;
- fenêtres, couverture et cellules ;
- baie de Somme : fonds et estran ;
- cours d'eau et ports ;
- tuiles de 11 ;
- mailles sans source ;
- outils communs, fichier par fichier ;
- monde, recette, preuve ;
- ce que Fable devra regarder au raccord ;
- le commit.

Termine par les références. Réponse finale : cinq lignes.
