Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D`, à partir de d118d2b (monde de75cf27e23c dans `build/`). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

À lire d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\` : `monde_manche_tuiles.md`, puis dans `journal\` : `monde_base_256_175.md`, `monde_raccord_256_175.md`, `monde_seine_eau_maree.md`, `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.5.2 (dont la règle des fleuves et rivières à marée) et § 7.12.

## 1. Fonds des rivières de la base (avant la tuile)
- La Touques et l'avant-port de Deauville sont en eau, mais posés à la PM95 sur 172 mailles sur 264 : presque jamais mouillés.
- Les fonds de la Risle sont comblés depuis la Seine et faux en amont (jusqu'à −8 m NM).
- Donne-leur leurs fonds selon le § 7.5.2 : les sondes du SHOM d'abord, sinon une cote `# ESTIME`, avec sa méthode dite (estran ou chenal de la carte, port d'échouage…).
- Les sondes ouvertes du SHOM (licence ouverte) entrent dans l'accord général d'ETDEL pour les téléchargements : sans compte ni connexion, au registre, licence vérifiée.
- Dis aussi d'où viennent les 31 mailles déjà en eau qui ont bougé de 0,02 à 0,55 m au raccord : 5 dans la Seine, 26 sur la plage de Deauville.

## 2. Tuile 9/255/175 : Ouistreham, l'Orne et le canal de Caen à la mer, Cabourg et la Dives, en base seule
La base, c'est les niveaux 9 et 11 : le niveau 11 le long des côtes, le 9 au large et dans les terres, sans villages ni bâti générique (§ 7.5.2). Pas de zone fine ici.

- **Fenêtres.** Dis lesquelles couvrent déjà la tuile (`base`, `base_bessin`…) et ce qui manque. Fais celles qui manquent comme `base_auge` : pavage C2, transformateur exact, `[mentions]` et rang dans `[maitres]`.
- **Cellules.** Une fenêtre avec de l'eau a sa cellule en édition 1. Une fenêtre toute à terre n'en a pas.
  - `base_bessin` (XX3BESIN, pilote validé par ETDEL le 15/11/2026) : `base_fonds` a changé depuis. Refais-la seulement si la tuile l'exige, et chiffre ce qui change.
  - `monde_s57/derives.py` (l. 324) s'arrête sur une fenêtre sans eau. Il est hors de ton périmètre : s'il bloque, dis-le.
- **Eau.**
  - L'Orne, la Dives et le canal de Caen à la mer suivent la règle du § 7.5.2.
  - Le canal est un bief à niveau tenu derrière les écluses de Ouistreham, pas un fleuve à marée : donne-lui son niveau d'après une source citée, sinon `# ESTIME`.
  - Leurs fonds viennent des sondes, comme au point 1.
- **Monde.**
  - Mets les fenêtres et les tuiles de 11 de la côte dans `config/monde.toml`.
  - Puis : `grilles`, `monde --tuile 9/255/175 --controle`, `donnees_moteur --monde`, `recette --monde`, `paquet --monde`, preuve.
  - Deux passes aux mêmes octets, recette CONFORME, preuve passée, `monde --controle` au bout.
  - Les cellules des maîtres gardent leurs octets. Celles de la base qui changent, tu dis pourquoi.
- **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_255_175\` : la tuile vue de haut, les fonds des rivières avant et après, la cellule neuve relue. Quatre vues au plus.

Ne touche pas à `docs/`. N'écris que dans ta copie, le scratchpad, `Monde\sources\telechargements\` et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus.

**Commit** sur `chantier/3D`, une fois les contrôles passés, un pour le point 1 et un pour la tuile :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ;
- en-tête ETDEL sur tout fichier neuf ;
- aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_255_175.md`, 20 lignes au plus :
- les fonds des rivières, et leurs sources ;
- les 31 mailles ;
- les fenêtres et les cellules, dont XX3BESIN ;
- l'Orne, la Dives et le canal ;
- monde, recette, preuve ;
- ce que Fable devra regarder au raccord ;
- les commits.

Termine par les références. Réponse finale : cinq lignes.
