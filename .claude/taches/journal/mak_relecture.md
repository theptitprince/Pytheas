<!-- ETDEL © 2026 — compte rendu : relecture à la source du tableau de prise de charge MaK VM 43 C (rien de modifié) -->
# Relecture du tableau de prise de charge MaK VM 43 C, édition 08.2012

- **PDF** : `D:\CLAUDE_CODE\_SIMU\Monde\sources\telechargements\caterpillar_mak_vm43c_guide\VM43C_Project_Guide_Propulsion_2012.pdf`, 10 408 551 octets (identique à la lecture précédente), sha256 `b3fda3f5…e169`. Registre : le registre de ce dépôt est un `source.toml` par dossier de `telechargements\` (au format de `aism_r0110`), ajouté dans le même dossier. Pas de `registre.csv` existant. Non versionné, rien exécuté, lu par pdftotext.
- **Édition** : *VM 43 C Project Guide – Propulsion*, « Edition August 2012 » (PDF p. 2 : « supersedes the previous edition »), pied de page « VM 43 C Propulsion - 08.2012 ». § 2.4 « Controllable pitch propeller operation » (courbe standard) p. 10 (PDF p. 21) ; § 2.4.1 « Optimized combinator curve » (« improved fuel consumption, efficiency and torque in part load ») p. 11 (PDF p. 22).
- **Tableau, identique sur les deux pages** (« Example for 16 M 43 C ») :
  | | Montée normale | Montée urgence | Descente normale | Descente urgence |
  |---|---|---|---|---|
  | Combinateur (« Comb. ») | 1→2 : 50 ; 2→5 : 180 | 1→5 : 50 | 5→1 : 30 | 5→1 : 10 |
  | Régime constant (« n const. ») | 3→4 : 45 ; 4→5 : 180 | 3→5 : 40 | 5→3 : 30 | 5→3 : 10 |
- **Unité** : non imprimée (ni dans la ligne ni en titre ni en note). Secondes supposées, non démontrées.
- **Points 1 et 2 : seulement lus sur la figure, aucune cote dans le texte.** Lecture sur la géométrie de la couche texte (position des étiquettes comparée aux graduations), précision environ ± 3 à 5 points, l'étiquette n'étant pas le point exact.
  - p. 10 : point 1 ≈ 60 % du régime, ≈ 4-5 % de puissance (début de la courbe « Recommended combinator curve ») ; point 2 ≈ 95-96 %, ≈ 51-52 % ; point 4 ≈ 100 %, ≈ 63 % ; point 5 ≈ 100-103 %, 100 % ; point 3 ≈ 100 %, ≈ 11-12 %.
  - p. 11 (courbe optimisée, mise en page plus décalée, deux échelles) : point 2 ≈ 95 %, ≈ 53 % ; point 1 environ 58-60 % ; points 3, 4, 5 étiquetés à droite de 100 %, donc non exploitables à moins de 5 points. Rien ne contredit la p. 10.
- **Départ de la montée** : le texte ne dit pas d'où elle part (Stop, ralenti ou début du combinateur). Seule indication : le point 1 est sur la courbe, à ≈ 60 % du régime et ≈ 5 % de puissance, ce n'est ni zéro ni le régime de ralenti.
- **Remarques du texte** : « Example for 16 M 43 C » (exemple, donc moteur en V précis) ; « Binding data (depending on the type of vessel, rated output, speed and the turbocharging system) will be established upon order processing » ; « The design area for the combinator has to be on the right-hand side of the theoretical propeller curve » ; surcharge à éviter par le dispositif de limitation de charge. Le texte ne dit rien de plus sur les durées : valeurs données à titre d'exemple, fixées à la commande.
- **Verdict : concorde**, sur tous les points comparés : 1→2 en 50, 2→5 en 180, urgence 50, descentes 30 et 10 ; régime constant 45/180/40/30/10 ; unité non imprimée ; point 1 ≈ 60 % et ≈ 5 % ; point 2 ≈ 95 % et ≈ 52 %. Seule nuance : la lecture du 23/11 donnait « ≈ 52 % » pour le point 2, la présente donne 51-53 %, dans la marge.
- **Limite** : les points ne sont pas cotés ; le départ de la montée et l'unité restent des hypothèses (ESTIME) ; les valeurs de bord d'ETDEL priment.

Références — utilisés : Caterpillar/MaK, *VM 43 C Project Guide – Propulsion*, Edition August 2012, pp. 2, 10-11 ; `.claude\taches\journal\mak_courbe_charge.md` ; `Monde\sources\telechargements\aism_r0110\source.toml` (format du registre). Utiles : `docs\10_physique.md` ; `navires\ferry_eflexer\navire.toml`.
