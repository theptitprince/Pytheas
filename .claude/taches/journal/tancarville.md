<!-- ETDEL © 2026 — journal tâche tancarville (agent monde_socle) -->
# Tancarville (question 77), 30/11/2026

- Changement, `config/zones/base.toml` : canal `biefs."relation/1742700"` mouillage 10,54 -> 3,5 (l. ~165-182 de commentaire ESTIME, ~200 la valeur) ; `[[fonds.chenaux]]` « Tancarville, avant-port Sud » (l. 80-92) : axe (630200/470800 -> 629601/470741 Lambert = 0,463508 E 49,473415 N -> 0,455225 E 49,473014 N), largeur 23,8 m, profondeur 3,0 m.
- Source : Pub 191 § 5.12 p. 157 relue (écluse Nord 0,4 m, Sud 3 m, tirant d'eau max 3,5 m). Recoupement : avis HAROPA 2022/044 (havre-port.com, lu le 30/11) : 3,50 m depuis le 07/03/2022 ; Fluviacarte : 3,50 m ; concordent. Aucun mouillage ni pied de pilote publié : lecture ESTIME = tirant d'eau seul (3,85 m avec 10 %).
- Conséquences au calcul (non rejoué) : fond du canal -7,89 -> -0,85 m NM (marche de 7 m avec le bassin de Lancement, qu'il prolonge sans porte) ; sonde dérivée de derives.py : +2,93 -> -4,11 m (le canal sortirait en « assèche » à la carte et à l'ECDIS : à voir avant la chaîne).
- Seuils : la règle de `fonds_chenaux` ne fait qu'approfondir (jamais remonter) : l'avant-port Sud mesuré est à -8,8 m NM, plus profond que 3 m, donc inchangé, sauf près de la porte (+2,08 m NM avant). La Nord (0,4 m) n'est portée par aucun fond ; seuil Sud non tenu par le fond du bief (-0,85 m NM, soit 3,5 m sous le plan).
- Essai court : passe « avant » faite (1246 s, empreinte mnt 522765602dc6...) ; passe « après » lancée puis arrêtée sur ordre du coordinateur (PC chargé). Mailles changées, cote au droit de la porte « après » : non mesurées. Avant : +2,08 m NM à 629601/470741.
- Preuve : aucun outil changé, fiche seule. Commit sur chantier/tancarville.
- Porte HBF-PORTE-0006 : proposition, non faite : `cabine = true` si le seuil 3 m est tenu ; seuil Sud 3 m et canal 3,5 m de tirant d'eau : le catalogue ne passe pas, donc inchangée.
- Non vérifié : passe « après », empreinte, chaîne dérivée.

Références : NGA Pub 191 (20e éd., 2022) § 5.12 ; havre-port.com, avis 2022/044 ; fluviacarte.com ; `docs/30_monde.md` ; monde_cadre_30_11.md.
