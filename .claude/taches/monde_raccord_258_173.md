Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu contrôles le raccord de la tuile 9/258/173 et tu le corriges s'il le faut. C'est le rôle étendu à Fable par ETDEL le 20/11/2026 (`D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_manche_tuiles.md`). Lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` et les règles des voies, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` : tu es dans la **voie nord**.

Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\manche_nord`, branche `chantier/manche_nord` (0336a0b, monde eeb885e51fce). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts de mesure : sous-dossier `nord\` de ton scratchpad.

À lire d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` :
- `monde_base_258_173.md` (la tuile) ;
- `monde_raccord_257_173.md` (le raccord précédent de la voie, et la liste des points du bord Est écrite pour cette tuile) ;
- `monde_raccord_254_175.md` ;
- `monde_cours_eau_classement.md` ;
- `monde_seine.md` (tronçons, PK).

Ensuite `docs/30_monde.md` § 7.4.2, 7.5.1, 7.5.2, 7.6.4 et 7.12.1, et la question 56.

## Règle d'ETDEL (21/11/2026)
La côte et les fonds suivent la recette et les règles : trait de côte à la PM du coefficient 95, fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.

## À contrôler
Ault, Cayeux, le Hourdel, la baie de Somme, Saint-Valery-sur-Somme, Le Crotoy, Abbeville. Une seule fenêtre neuve : `base_baie_somme` (rang 23, XX3BSOMM éd. 1), sur toute la tuile.

Deux outils communs ont changé :
- `base_fonds.fonds_mer_carte`, actif par la seule clé `[eau.carte."mer/<nom>"]` ;
- `grilles._bases`, où une maille à moins de JOINT du bord de sa fenêtre prend la terre ou l'eau de son MNT, et seulement là où l'assertion casserait.

Relis-les et dis s'ils laissent bien toutes les autres fenêtres aux mêmes octets.

Les bords à regarder :
- le bord Ouest à 1,40625° E, avec `base_mers` et `base_large_dieppe` et les tuiles 9/257/173, 11/1031/693 et 11/1031/694 : bout de côte à 50,081332° N, dix bouts d'isobathe de XX3MERSB, marches des grilles changées à leurs dernières colonnes ;
- le bord Nord à 50,2893° N, avec 9/258/172, de la voie de l'extrême nord (pas encore au monde) ;
- les tuiles de 11 1032 et 1033/692 et 693.

Pour chacun :
- relief et fonds aux niveaux 11 et 9 et dans `fonds_25`, aucune maille sans source, trait de côte continu ;
- `terrain.glb` sans fente ni marche visible, et le contrôle des bords de `monde --controle` qui passe ;
- isobathes de XX3BSOMM, XX3MERSB et XX3LDIEP jointives aux bords, tranches discordantes chiffrées.

Points à expliquer et à juger :
- **Fonds de la baie de Somme** : la tranche de la carte du SHOM 01, avec le relief du MNT de façade ramené dans la tranche. Contrôle les paliers du § 7.6.4 (part d'une tranche à la même valeur) et la concordance avec la carte. Dis aussi ce que deviennent les hauteurs découvrantes de la carte, que l'outil ne lit pas.
- **Le Crotoy** : le bassin de chasse est exclu, avec deux mailles autour (débord du bleu de 45 m). Vérifie qu'il ne reste aucune fosse.
- **Classement** : tout est en décor, Saint-Valery-sur-Somme compris (source de la commune, 2026, contre la Pub 191). Vérifie les barrières de rive à rive au contact OSM et les sources citées.
- **Barrière de la Seine à la fin du T3** (`base_seine_aval.toml`, commit 4dfb655), PK ≈ 323,4, 373 m. Vérifie sa place sur `monde_seine.md` et qu'elle ferme le fleuve d'une rive à l'autre. La tuile de 13 4110/2798 de la zone `embouchure_seine` dépasse la barrière de 35 ha : dis-le seulement, sans toucher à la zone.

## À corriger, si c'est un défaut
- Plus petite correction, à la source : fiche de `base_baie_somme` ou de `base_seine_aval` (classement seul), ou outil de la base. Ne retouche jamais une sortie.
- Une correction qui changerait les octets d'une fenêtre d'une autre tuile déjà faite, ou un outil commun au-delà de ce qu'il est déjà, ne se fait pas ici. Décris-la, chiffre-la, et arrête-toi sur ce point.
- Rejoue la chaîne jusqu'au monde : `monde --tuile … --controle`, qui refait les voisines. Attendu : deux passes aux mêmes octets, recette `--monde` CONFORME, preuve passée, `monde --controle` au bout, puis `paquet --monde --controle` à la même version.
- Ne touche ni aux maîtres du Havre, de Port 2000, d'Antifer et de l'estuaire, ni à leurs cellules, ni à `docs/`, ni à `outils/monde_socle/maree_*.py`.

Vues dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_258_173\raccord\` : trois au plus, dont une de la baie (tranches de la carte contre fonds).

N'écris que dans ta copie, ton scratchpad (sous-dossier `nord\`) et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus. Si tu manques de place, arrête-toi entre deux étapes et écris l'état exact dans le journal.

**Commit** sur `chantier/manche_nord`, s'il y a une correction :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — raccord de la tuile 9/258/173 : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord_258_173.md`, 15 lignes au plus : chaque point (cause, jugement, correction), monde, recette, commit. Termine par les références. Réponse finale : cinq lignes.
