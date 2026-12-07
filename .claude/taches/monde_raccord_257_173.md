Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu contrôles le raccord de la tuile 9/257/173 et tu le corriges s'il le faut (rôle étendu à Fable par ETDEL le 20/11/2026, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_manche_tuiles.md`). Lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` et les règles des voies, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` : tu es dans la **voie nord**.

Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\manche_nord`, branche `chantier/manche_nord` (3f22fe9, monde ff7957411443). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

À lire d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `monde_base_257_173.md` (la tuile), `monde_raccord_256_173.md` (le raccord précédent de la voie), `monde_cours_eau_classement.md`, `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.5.1, 7.5.2, 7.6.4 et 7.12.1.

## Règle d'ETDEL (21/11/2026)
La côte et les fonds suivent la recette et les règles : trait de côte à la PM du coefficient 95, fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.

## À contrôler
Côte de Saint-Valery-en-Caux à Dieppe et au Tréport, et le large ; `base_dieppe` (déjà au monde, XX3DIEPP inchangée) et les fenêtres neuves bornées sur la tuile `base_mers` (rang 21, bande de 447 m à l'est de 1°24' E, XX3MERSB) et `base_large_dieppe` (rang 22, au nord de 50°15' N, XX3LDIEP). Aux bords communs de ces fenêtres, au bord Ouest avec 9/256/173, au bord Sud avec 9/257/174 (pas encore au monde), au bord Est avec 9/258/173 (pas encore au monde) et aux six tuiles de 11 neuves :
- relief et fonds aux niveaux 11 et 9 et dans `fonds_25` ; aucune maille sans source ; trait de côte et falaises continus d'une tuile à l'autre ;
- `terrain.glb` sans fente ni marche visible ; le contrôle des bords de `monde --controle` passe ;
- isobathes de XX3DIEPP, XX3MERSB, XX3LDIEP et XX3LCAUX jointives aux bords (130 m de tranches discordantes sur 49,7 km entre XX3DIEPP et XX3LDIEP, 23 croisements d'isobathes : à juger).

Points relevés par l'agent de la tuile, à expliquer et à juger :
- le bord Est à 1,40625° E : la côte de Mers-les-Bains y quitte le monde ; `base_mers` est une bande étroite qui porte une côte. La tuile 9/258/173 la prolongera par `base_somme` : dis ce qu'il faudra y vérifier ;
- la couture de terre de 2 cm (3,9 cm au plus) entre `base_dieppe` et `base_mers`, `base_mers` n'ayant que le site RAM « Le Tréport » ;
- 11/1029/694, en mer à 2,5 km de la côte, laissé au niveau 9 : juge si la règle des tuiles de 11 (côtières seulement) le veut ;
- **classement** : Saint-Valery-en-Caux en décor contre la Pub 191 (« small coasters ») ; vérifie sur une source ouverte récente (site du port, avis, trafic) et juge. Dieppe (avant-port, arrière-port, bassins du Canada et de Paris) et Le Tréport (avant-port, port du Commerce) simulés ; Duquesne, pêche et plaisance du Tréport, canal maritime en décor : barrières WGS84 à la bonne place ?
- la preuve de départ ne s'est pas jugée (rang 22 en avance dans `monde.toml`) : la preuve finale a passé 27/27 ; dis si quelque chose reste à vérifier.

## À corriger, si c'est un défaut
- Plus petite correction, à la source : fiche de `base_mers`, `base_large_dieppe` ou `base_dieppe` (classement seul), outil de la base ou `grilles`. Ne retouche jamais une sortie.
- Une correction qui changerait les octets d'une fenêtre d'une autre tuile déjà faite (`base_fecamp`, `base_large_caux`, `base`…), ceux de XX3DIEPP, ou un outil commun lu par l'autre voie ne se fait pas ici : décris-la, chiffre-la, et arrête-toi sur ce point.
- Rejoue la chaîne jusqu'au monde (la voie a l'ancien `monde.py` : `monde` complet si l'emprise change), deux passes aux mêmes octets, recette `--monde` CONFORME, preuve passée, `monde --controle` au bout, puis `paquet --monde --controle` à la même version.
- Ne touche ni aux maîtres du Havre, de Port 2000, d'Antifer et de l'estuaire, ni à leurs cellules, ni à `docs/`, ni à `outils/monde_socle/maree_*.py`.

Vues dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_257_173\raccord\` : trois au plus.

N'écris que dans ta copie, le scratchpad (sous-dossier `nord\`) et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus (la voie sud et son raccord travaillent dans `chantiers\manche_sud`).

**Commit** sur `chantier/manche_nord`, s'il y a une correction :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — raccord de la tuile 9/257/173 : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord_257_173.md`, 15 lignes au plus : chaque point (cause, jugement, correction), monde, recette, commit. Termine par les références. Réponse finale : cinq lignes.
