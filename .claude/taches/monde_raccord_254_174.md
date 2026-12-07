Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu contrôles le raccord de la tuile 9/254/174 et tu le corriges s'il le faut. C'est le rôle étendu à Fable par ETDEL le 20/11/2026 (`D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_manche_tuiles.md`). Lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` et les règles des voies, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` : tu es dans la **voie sud**.

Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\manche_sud`, branche `chantier/manche_sud` (b527656, monde 4025169802d7). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts de mesure : sous-dossier `sud\` de ton scratchpad.

À lire d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` :
- `monde_base_254_174.md` (la tuile) ;
- `monde_raccord_254_175.md` (le raccord précédent de la voie) ;
- `monde_raccord_257_173.md` (sondes absentes des cellules de bande, éclats d'isobathes) ;
- `monde_cours_eau_classement.md` ;
- `monde_outils_tuile.md`.

Ensuite `docs/30_monde.md` § 7.5.1, 7.5.2, 7.6.4 et 7.12.1, et les questions 56 (petits ports en décor) et 34.

## Règle d'ETDEL (21/11/2026)
La côte et les fonds suivent la recette et les règles : trait de côte à la PM du coefficient 95, fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.

## À contrôler
Grandcamp, Utah, Saint-Vaast, Barfleur, Gatteville, la côte Nord du Cotentin jusqu'à 1,40625° O, et le large. Fenêtres neuves : `base_val_de_saire` (rang 15, XX3VSAIR éd. 1), au sud de 49°45' N, et `base_large_cosqueville` (rang 16, XX3LCOSQ éd. 1), au nord, toutes deux de 1,40625° à 1,3° O. Le classement est dans `base_bessin.toml`.

Les bords à regarder :
- les bords communs des deux fenêtres neuves avec `base_bessin`, `base_large_barfleur` et `base_douve` ;
- le bord Sud, avec 9/254/175 ;
- le bord Est, avec 9/255/174 ;
- le bord Ouest à 1,40625° O, avec 9/253/174, que la voie de l'extrême sud prépare (pas encore au monde) ;
- le bord Nord à 49,838° N, avec 9/254/173, de la voie du large (pas encore au monde) ;
- les tuiles de 11 1016 à 1018/697 à 699.

Pour chacun :
- relief et fonds aux niveaux 11 et 9 et dans `fonds_25` ; aucune maille sans source ; trait de côte et falaises continus d'une tuile à l'autre ;
- `terrain.glb` sans fente ni marche visible ; le contrôle des bords de `monde --controle` passe ;
- isobathes de XX3VSAIR, XX3LCOSQ, XX3BESIN et XX3LBARF jointives aux bords ; tranches discordantes chiffrées ;
- le coin où `base_bessin` et `base_large_cosqueville` ne se touchent qu'en un point : l'outil de couture s'y arrête, ce qui est attendu. Vérifie qu'aucune maille n'y reste sans fenêtre et qu'aucune n'y est en double.

Points relevés par l'agent de la tuile, à expliquer et à juger :
- **XX3VSAIR sans sonde** : même cas que XX3LCAUX, XX3MERSB et XX3LDIEP (`derives.py`, carrés de 3,6 km). Dis-le seulement, sans y toucher : c'est un outil commun, repris à part.
- **Ruban de mer entre Lestre et Quinéville, tout en estran** : est-ce conforme à la carte du SHOM (teinte, isobathe 0) ? Si c'est un défaut, d'où vient-il ?
- **Étang de Gattemare en partie en mer dans `base_bessin`** : l'étang est-il relié à la mer d'après la carte et OSM ? Une eau fermée prise pour de la mer est un défaut à la source (fiche ou trait de côte de `base_bessin`).
- **Classement** : Barfleur en décor sur le rapport d'activité 2024 du Département de la Manche ; Saint-Vaast, Grandcamp, la Sinope et la Saire derrière leurs barrières. Vérifie que chaque barrière ferme son eau de rive à rive, au contact OSM, et que la source citée dit bien ce qu'on lui fait dire. Ne touche pas à Isigny.

## À corriger, si c'est un défaut
- Plus petite correction, à la source : fiche de `base_val_de_saire`, `base_large_cosqueville` ou `base_bessin`, ou outil de la base. Ne retouche jamais une sortie.
- Une correction qui changerait les octets d'une fenêtre d'une autre tuile déjà faite, ou un outil commun lu par d'autres voies, ne se fait pas ici. Décris-la, chiffre-la, et arrête-toi sur ce point. Une correction de `base_bessin` qui change XX3BESIN est permise si elle est nécessaire : dis-la et chiffre-la.
- Rejoue la chaîne jusqu'au monde : `monde --tuile … --controle`, qui refait les voisines. Attendu : deux passes aux mêmes octets, recette `--monde` CONFORME, preuve passée, `monde --controle` au bout, puis `paquet --monde --controle` à la même version.
- Ne touche ni aux maîtres du Havre, de Port 2000, d'Antifer et de l'estuaire, ni à leurs cellules, ni à `docs/`, ni à `outils/monde_socle/maree_*.py`.

Vues dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_254_174\raccord\` : trois au plus.

N'écris que dans ta copie, ton scratchpad (sous-dossier `sud\`) et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus. D'autres voies travaillent dans `manche_nord`, `manche_large`, `manche_ext_nord`, `manche_ext_sud` et `antifer`. Si tu manques de place, arrête-toi entre deux étapes et écris l'état exact dans le journal.

**Commit** sur `chantier/manche_sud`, s'il y a une correction :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — raccord de la tuile 9/254/174 : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord_254_174.md`, 15 lignes au plus : chaque point (cause, jugement, correction), monde, recette, commit. Termine par les références. Réponse finale : cinq lignes.
