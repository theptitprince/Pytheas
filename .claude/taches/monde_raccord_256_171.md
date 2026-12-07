Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu contrôles le raccord de la tuile 9/256/171 (de Seaford à Hastings, `base_hastings`) et tu le corriges s'il le faut. C'est le rôle étendu à Fable par ETDEL le 20/11/2026 (`D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_manche_tuiles.md`). Lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` et les règles des voies, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` (Ponytail ultra compris) : tu es dans la **voie de la côte anglaise est**.

Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_est`, branche `chantier/manche_angl_est`, tuile au commit 8fc71a8, monde 7dfde1f089d4 (contrôle de l'orchestrateur rejoué : `paquet --monde --controle` passé, disque = manifeste). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts de mesure : sous-dossier `angl_est\raccord\` de ton scratchpad.

À lire d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\` : `monde_base_256_171.md` et son journal `journal\monde_base_256_171.md` (la tuile) ; `journal\monde_base_256_172.md` et `journal\monde_raccord_256_172.md` (Beachy Head, la voisine Sud) ; `journal\monde_raccord_ext_nord.md` (raccord d'une tuile de l'extrême nord). Ensuite `docs/30_monde.md` § 7.3.4, 7.4.1, 7.4.2, 7.5.2, 7.6.4, 7.12.1, et les questions 45, 59 et 60.

## Règles d'ETDEL
- 21/11/2026 : la côte et les fonds suivent la recette et les règles : trait de côte à la PM du coefficient 95, fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.
- 24/11/2026 : règles et décisions à la lettre, sans cas particulier ; un écart à la réalité se note, il ne se corrige pas par une exception.

Aucun téléchargement : un manque se liste (source, URL, licence, taille, usage) et t'arrête sur ce point.

## À contrôler
- **Couture Sud avec `base_beachy_head`** (seule voisine faite ; 9/255/171 et 9/257/171 n'existent pas encore) : mer et terre égales au bit, aucun recouvrement, isobathes jointives ; le bout de l'isobathe de 20 m de BBHD à 350 m de son pendant et les tranches discordantes (43 m sur 49,6 km) : cause et jugement. `terrain.glb` sans fente ni marche ; les deux terrains voisins changés (9/256/172 et 11/1025/688) comparés sommet à sommet à leur état de bf59821, pas seulement par les bords de `monde --controle`.
- **Bords Ouest (0°) et Est (0,703125° E)** : sommets donnés au journal ; dis s'ils sont propres à être repris tels quels par 9/255/171 et 9/257/171 (méridien de la tuile, arrondi, terre et mer au bord), et le niveau moyen en ODN au bord (interpolé de Brighton Marina et Hastings Pier, `# ESTIME`) que les voisines devront prolonger.
- **Fonds du port de Newhaven** : EMODnet y découvre ou reste à 0,5–2,3 m au-dessus du ZH devant East Quay, là où la Pub 191 donne 4,5 à 5 m ; North Quay de −1,4 à +3,9 m contre 2,1 m. Aucune carte du SHOM au niveau 14 ne couvre le lieu. Juge par la règle (relevé de la carte d'abord, mesure où la carte ne dit rien, sinon `# ESTIME` dite) si la partie simulée peut rester ainsi ou si une cote publiée doit la remplacer, et par quelle voie la plus petite, à la source.
- **Classement et barrières** (§ 7.5.2) : Newhaven simulé jusqu'au bout de North Quay ; marina, Ouse amont, Sovereign Harbour en décor ; barrières lues sur les contours OSM (`# ESTIME`). Relis les sources citées.
- **Relief** : Seaford Head et Fairlight face à la Pub 191 ; Seven Sisters face à une source ouverte si tu en trouves une (sinon dis-le).
- **Question 59** : 19,7 km² de la vallée de l'Ouse peints en estran au seuil fixe de 3,15 m, 754 ha d'eau entre le ZH du monde et celui du lieu. Dis seulement si le chiffre est juste ; `monde.py` ne se touche pas (la session « monde » le traite).
- **Outils communs** `base_terre.surfaces` (`[sources].osm_eau`) et `base_fonds.fonds_rivieres` (rivière sans carte ni Litto3D) : relis-les et dis s'ils laissent toutes les autres fenêtres aux mêmes octets.

## À corriger, si c'est un défaut
- Plus petite correction, à la source : fiche de `base_hastings`, ou outil de la base. Ne retouche jamais une sortie.
- Une correction qui changerait les octets d'une fenêtre d'une autre tuile déjà faite, ou un outil commun au-delà de ce qu'il est déjà, ne se fait pas ici : décris-la, chiffre-la, arrête-toi sur ce point.
- S'il y a correction, rejoue la chaîne : `grilles --controle` (deux fois si « fonds_25 change »), `monde --tuile 9/256/171` et ses six tuiles de 11 `--controle`, `donnees_moteur --monde --controle`, `paquet --monde --controle`, `recette --monde`, `preuve --monde`, `monde --controle`, puis `paquet --monde --controle` à la même version. Attendu : recette CONFORME, preuve 27/27, disque = manifeste.
- Ne touche ni aux maîtres au détail, ni à `docs/`, ni au suivi, ni à `chantiers\3D`, ni à `outils/monde_socle/maree_*.py`.

Vues dans `D:\CLAUDE_CODE\_SIMU\captures\monde_tuiles\9_256_171\raccord\` : trois au plus, dont les fonds de Newhaven.

N'écris que dans ta copie, ton scratchpad et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus : d'autres sessions font tourner des chaînes Monde sur la machine. Si l'orchestrateur annonce une plage de calme, suspends tes calculs. Si tu manques de place, arrête-toi entre deux étapes et écris l'état exact dans le journal.

**Commit** sur `chantier/manche_angl_est`, s'il y a une correction :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — raccord de la tuile 9/256/171 : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; aucun MNT ni donnée tierce dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord_256_171.md`, 15 lignes au plus : chaque point (cause, jugement, correction), monde, recette, commit ; fini par ce qui n'a pas été fait ou vérifié, puis les références (documents utilisés, puis utiles). Réponse finale : cinq lignes.
