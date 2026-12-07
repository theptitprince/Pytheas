Règles communes aux deux voies de la base de la Manche (décision d'ETDEL du 21/11/2026 : « Oui, deux voies »). Chaque tâche de tuile et de raccord d'une voie y renvoie.

## Les voies
| Voie | Copie | Branche | Tuiles de 9, dans l'ordre | Rangs `[maitres]` réservés |
|---|---|---|---|---|
| Nord, jusqu'à Dunkerque | `D:\CLAUDE_CODE\_SIMU\chantiers\manche_nord` | `chantier/manche_nord` | 256/173, 257/174, 257/173 (Dieppe), 258/173 (Somme), 258/172 (Boulogne), 258/171 (Calais), 259/171 (Dunkerque) ; puis le large 255/173, 256/172, 257/172, 255/172 | 20 à 29, puis 40 à 49 |
| Sud, jusqu'à Cherbourg | `D:\CLAUDE_CODE\_SIMU\chantiers\manche_sud` | `chantier/manche_sud` | 255/174 (avec `base_large_barfleur`), 254/175 (Port-en-Bessin), 254/174 (Barfleur), 254/173 (large), 253/174 (Cherbourg) | 12 à 19, puis 30 à 39 |

Voie du large (ETDEL, 22/11/2026 : l'autre « Orchestrateur monde » prend les tuiles toutes en mer) : copie `chantiers\manche_large`, branche `chantier/manche_large`, rangs 50 à 59. Ses tuiles : 9/254/173, 9/255/173, 9/255/172, 9/257/172. 9/256/172 revient à la voie nord : Beachy Head y entre (0,150 km², 1,7 km de côte, au sud jusqu'à 50,73442° N ; mesure du 22/11/2026). Ses téléchargements de terre anglaise se demandent à l'orchestrateur général (question 45). Ces tuiles sortent des voies nord et sud. L'orchestrateur des voies côtières reste le seul à fusionner dans `chantier/3D`.
Voies des extrémités (ETDEL, 22/11/2026 : une troisième session, « Tuiles orchestrateur monde », part des extrémités et remonte vers les voies) :
- extrême nord : copie `chantiers\manche_ext_nord`, branche `chantier/manche_ext_nord`, tuiles 9/259/171, 9/258/171, 9/258/172, rangs 70 à 79 ;
- extrême sud : copie `chantiers\manche_ext_sud`, branche `chantier/manche_ext_sud`, tuile 9/253/174 (fenêtres à l'ouest de 1,40625° O), rangs 80 à 89.

Ces tuiles sortent des voies nord et sud. La voie nord s'arrête à 9/258/173, la voie sud à 9/254/174. Côte anglaise : rangs 60 à 69, puis 90 à 99, puis 120 et au-delà. Maîtres au détail (zones fines) : 100 à 119, donnés par l'orchestrateur du monde ; Antifer = 100 (22/11/2026).

- Une voie ne fait jamais une tuile de l'autre. Une fenêtre neuve prend le premier rang libre de sa voie, dans l'ordre d'entrée ; un rang ne se réattribue jamais. Si un outil refuse un trou dans les rangs, arrête-toi et dis-le.
- Les deux copies sont coupées de `chantier/3D` au même commit. L'orchestrateur fusionne une voie à la fois dans `chantier/3D`, après chaque tuile et son raccord, y refait le monde entier, la recette et la preuve ; seul ce monde fait foi. L'autre voie reprend `chantier/3D` (`git merge chantier/3D`) avant sa tuile suivante, sur son ordre.

## Fichiers partagés entre les voies
- `config/monde.toml` : n'ajoute que les lignes de ta voie (tes rangs, tes fenêtres en fin de la liste `base`, tes tuiles de 11 et de 9), avec leur commentaire daté. Ne réordonne ni ne reformule les autres lignes.
- `sources/registre.csv` : ajoute tes jeux en fin de fichier, sans toucher aux autres lignes.
- Outils communs (`outils/monde_socle/base_*.py`, `grilles.py`, `outils/monde_s57/derives.py`, `monde.py`…) : un changement est permis s'il est nécessaire ; il doit laisser toutes les fenêtres existantes aux mêmes octets (coutures, `monde --controle`), sinon arrête-toi et dis-le. Chaque changement d'outil commun se dit au compte rendu, fichier par fichier.
- Jamais `outils/monde_socle/maree_*.py`, ni le passage de `maree/` et de `plans_eau.json` dans `paquet --monde` et `donnees_moteur` : la tâche B de l'orchestrateur de la marée (copie `chantiers\maree_seine`) y écrit. S'il faut y toucher, arrête-toi et dis-le.
- `Monde\sources\telechargements\` est commun aux deux voies : avant un téléchargement, vérifie que le jeu n'y est pas déjà ; écris dans un sous-dossier propre au jeu.
- Jamais `docs/`, ni le suivi `monde_manche_tuiles.md` : l'orchestrateur les tient.

## Ponytail ultra (ETDEL, 18/11/2026, rappelé le 23/11/2026)
- Fais le plus petit changement complet.
- Réemploie l'existant avant tout code neuf.
- N'ajoute rien qui n'est pas demandé.
- Conteste, avant de le faire, ce que le besoin ne justifie pas dans la demande.
- Finis le compte rendu par ce qui n'a pas été fait ou vérifié.

## Commun avec la tâche
- Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis ta copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Les sources sont lues dans `D:\CLAUDE_CODE\_SIMU\Monde\sources` (`outils/chemins.py`).
- `build/` et les MNT de base (`maitres/base*/mnt_maitre.tif`) de ta copie y ont été copiés depuis `chantiers\3D` : ils sont à toi seul.
- Côte et fonds par la recette et les règles, rivières comprises (ETDEL, 21/11/2026) : trait de côte à la PM du coefficient 95 ; fonds du relevé de la carte (§ 7.4.2, § 7.6.4) ; mesures seulement là où la carte ne dit rien ; à défaut une cote `# ESTIME` dite.
- Cours d'eau classés comme les bassins d'un port (§ 7.5.2) : simulée la partie naviguée en commerce par des navires de 50 m ; le reste en décor, derrière une barrière invisible ; le classement se lit sur la carte, les instructions nautiques ou le site du port, ne se demande pas à ETDEL et figure dans `[eau]` de la fiche. Modèle : le classement de la tâche `monde_cours_eau_classement`.
- Fenêtre toute à terre : pas de cellule. Fenêtre avec de l'eau : sa cellule en édition 1.
- Téléchargements : accord général d'ETDEL du 20/11/2026 pour la Manche, sans compte ni connexion, chaque jeu au registre, licence vérifiée ; un jeu dont la licence n'est pas ouverte s'arrête et se dit. Terre anglaise (ETDEL, 22/11/2026, question 45) : les téléchargements d'une tuile qui porte de l'Angleterre, OS Terrain 50 compris, se demandent à la session « Orchestrateur général simulation ». La liste se fait par jeu : source, URL, licence, taille, usage. Un jeu qui demande un compte ou dont la licence interdit l'usage reste à ETDEL.
- Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus.
- Monde de la voie (raccord de 9/256/173, 22/11/2026) : la palette du sol lointain se mesure sur l'emprise de toutes les tuiles. Une tuile qui agrandit cette emprise change l'image du sol de toutes les tuiles : lance alors `monde` complet, pas `monde --tuile`, avant `donnees_moteur` (corrigé dans `chantier/3D` en 1cdfa23 : la palette se mesure sur une emprise fixe ; tant que ta voie n'a pas fusionné `chantier/3D`, la règle tient ; après, `monde --tuile` suffit, mais le premier `monde` après la fusion est complet). Recette au bord du monde corrigée dans `chantier/3D` en a94680a : un point hors des tuiles de 9 écrites n'est plus jugé ; après la fusion de `chantier/3D` dans ta voie, une fenêtre dont la carte dépasse les tuiles du monde ne fait plus échouer la recette. Dans tous les cas, après le `monde --controle` final, relance `paquet --monde --controle` : la version doit rester la même (disque = manifeste), sinon refais la chaîne depuis `donnees_moteur`.
- Commit sur la branche de ta voie, contrôles passés : identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message en français commençant par « Monde, travail en cours vers 0.29.0 — » ; aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.
