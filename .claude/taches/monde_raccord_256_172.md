Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu contrôles le raccord de la tuile 9/256/172 (Beachy Head et le large) et tu le corriges s'il le faut. C'est le rôle étendu à Fable par ETDEL le 20/11/2026 (`D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_manche_tuiles.md`). Lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` et les règles des voies, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` (Ponytail ultra compris) : tu es dans la **voie nord**.

Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\manche_nord`, branche `chantier/manche_nord`. La tuile est au commit 93976fd. L'orchestrateur y a fusionné `chantier/3D` après la fusion du large (9/257/172, `base_large_berck`, rang 52) et y a recopié `build\monde`, les MNT, les dérivés, les aperçus et les cellules neuves : le commit de départ est donné dans le message de lancement. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts de mesure : sous-dossier `nord\` de ton scratchpad.

À lire d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `monde_base_256_172.md` (la tuile), `monde_raccord_255_172.md`, `monde_raccord_258_173.md`, et le journal de la tuile 9/257/172 de la voie du large (`monde_base_257_172.md` et son raccord). Ensuite `docs/30_monde.md` § 7.4.1, 7.4.2, 7.6.4 et 7.12.1, et les questions 45 et 59.

## Règle d'ETDEL (21/11/2026)
La côte et les fonds suivent la recette et les règles : trait de côte à la PM du coefficient 95, fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.

## Téléchargement accordé (un seul)
Accord de l'orchestrateur général du 24/11/2026, par délégation d'ETDEL (question 45) : EMODnet Digital Bathymetry, `emodnet__mean`, extrait WCS
`https://ows.emodnet-bathymetry.eu/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId=emodnet__mean&subset=Lat(50.28,50.75)&subset=Long(0.00,0.71)&format=image/tiff`.
- CC-BY 4.0, sans compte, environ 1 à 2 Mo. Si le service demande un compte ou si la taille dépasse nettement 10 Mo, arrête-toi et dis-le.
- Par `outils/monde_socle/telecharger.py` (une ligne de `TABLE`, comme `emodnet_bathymetrie_ouest`), dans `Monde\sources\telechargements\emodnet_bathymetrie_beachy\`, inscrit en fin de `sources/registre.csv` avec licence et date ; mention au `[mentions]` de la fiche. Rien d'autre à télécharger.
- Usage : remplacer les 1 504 mailles comblées au pied de la falaise (et les 1 552 au-dehors, si elles sont dans une fenêtre de ta voie), par la fiche de `base_beachy_head` et la chaîne, en LAT ramené au NM par `maree/ZH.f32` comme les autres extraits EMODnet. Aucune retouche de sortie.

## À contrôler
- **Coutures** de `base_beachy_head` avec `base_large_sussex` (Ouest), `base_large_caux` (Sud), `base_large_berck` (Est, absente de la copie de la tuile : c'est le point neuf) et `base_large_dieppe` (coin Sud-Est) : mer égale au bit, aucun recouvrement, isobathes jointives, tranches discordantes chiffrées ; `terrain.glb` sans fente ni marche ; contrôle des bords de `monde --controle`.
- **Falaise** : la pente lissée par le bilinéaire sur 50 à 100 m (OS 157,0 m au bord, MNT 131,5 m). Juge si la règle et le pas de la grille l'expliquent, sinon corrige à la source par la plus petite voie.
- **Comblement** au pied de la falaise, remplacé par EMODnet : blocs à bords droits disparus, tranche 0–2 m et isobathes, estran.
- **Niveau moyen en ODN** (`# ESTIME`, Brighton Marina et Hastings Pier) : méthode et sources.
- **Estran du sol** de 14 ha contre 1 à 2 ha réels (question 59) : dis seulement ce qu'il devient après EMODnet ; `monde.py` ne se touche pas.
- **Outils communs** `base_terre.lire_overpass` et `base_fonds.relief_odn` : relis-les et dis s'ils laissent toutes les autres fenêtres aux mêmes octets.

## À corriger, si c'est un défaut
- Plus petite correction, à la source : fiche de `base_beachy_head`, ou outil de la base. Ne retouche jamais une sortie.
- Une correction qui changerait les octets d'une fenêtre d'une autre tuile déjà faite, ou un outil commun au-delà de ce qu'il est déjà, ne se fait pas ici : décris-la, chiffre-la, arrête-toi sur ce point.
- Rejoue la chaîne : `grilles --controle` (deux fois si « fonds_25 change »), `monde --tuile 9/256/172 --tuile 11/1025/688 --controle`, `donnees_moteur --monde --controle`, `paquet --monde --controle`, `recette --monde`, `preuve --monde`, `monde --controle`, puis `paquet --monde --controle` à la même version. Attendu : recette CONFORME, preuve 27/27, disque = manifeste.
- Ne touche ni aux maîtres au détail, ni à `docs/`, ni à `outils/monde_socle/maree_*.py`.

Vues dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_256_172\raccord\` : trois au plus, dont le pied de la falaise avant et après EMODnet.

N'écris que dans ta copie, ton scratchpad (sous-dossier `nord\`), `Monde\sources\telechargements\emodnet_bathymetrie_beachy\` et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus. Si tu manques de place, arrête-toi entre deux étapes et écris l'état exact dans le journal.

**Commit** sur `chantier/manche_nord`, s'il y a une correction :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — raccord de la tuile 9/256/172 : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; aucun MNT ni donnée tierce dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord_256_172.md`, 15 lignes au plus : chaque point (cause, jugement, correction), téléchargement, monde, recette, commit ; fini par ce qui n'a pas été fait ou vérifié, puis les références. Réponse finale : cinq lignes.
