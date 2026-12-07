Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md`, et les documents qu'elle cite (dans `docs/30_monde.md`, surtout § 7.8.4 « Remarquables », § 7.9.3, § 7.12.1). Lis ensuite les journaux `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_le_havre_amers_3d.md` (ton travail d'avant, avec la relecture de l'agent principal) et `monde_le_havre_amers_choix_maitre.md` (ta donnée d'entrée : à lire en entier). Tu travailles pour l'agent principal, dans la copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D` ; rien n'y est commité depuis le gel 3 : ne remets rien à l'état du dépôt). Aucun commit, aucun push.

**À lancer seulement après la tâche `monde_le_havre_amers_choix_maitre`, relue par l'agent principal.**

## But
Appliquer en 3D les choix qu'ETDEL a faits le 12/11/2026 sur la planche des amers, et lui redonner la planche et les vues.

## Décisions d'ETDEL (12/11/2026)
1. **Musoirs** : ses modèles `feu_digue_nord` et `feu_digue_sud` à la place des tourelles de la banque de balisage.
2. **Fronts Perret** : les quatre modèles de sa bibliothèque sont posés (ce qui est très caractéristique d'une ville ou d'un port est gardé ; le reste de la ville viendra avec le bâti collé, pas ici).
3. **Mât de 19 m** (`LHV-LNDMRK-0004`) : variante à l'échelle du modèle de 35 m.
4. **Pied** : la jupe du modèle est gardée ; le pied du modèle est à la cote du sol du monde au point cartographié, la jupe comble la pente ; plus aucun modèle n'est enfoncé.
5. **Saint-Joseph** : modèle laissé 4 m trop haut (un amer se prend en relèvement, non en hauteur). L'écart reste listé.
6. **Vigie** : l'inscription du fût est gardée, son image (`fut.jpg`, 1020 × 2044, 11,1 Mo en mémoire vidéo) est réduite à 128 × 256 (0,17 Mo). Aucune autre image n'est touchée.

## Ce que le maître donne (tâche d'avant)
- `LHV-BCNLAT-0011` et `-0013` nomment `feu_digue_nord` et `feu_digue_sud` (`x3d_modele`, `x3d_cap`) : la tourelle de la banque de balisage n'est plus construite pour une marque qui nomme un remarquable ; ses feux restent, à la cote du maître.
- `x3d_dans` : l'objet est déjà représenté par le modèle de l'objet désigné, rien n'est construit pour lui. Le mât du musoir Nord (`LHV-LNDMRK-0010`) n'est donc plus un fût.
- Quatre `BUISGL` (`LHV-BUISGL-0002` à `-0005`) nomment les fronts Perret : cap 0°, dans le patch, sans `HEIGHT` (pas de sommet à comparer).
- Dix-huit objets nomment un modèle : les douze d'avant, les deux tours (`feu_digue_nord` au cap 290° ; `feu_digue_sud` au cap **264°**, corrigé par l'agent principal : la fiche du modèle met la plate-forme d'Est en Ouest, le musoir court du Sud-Sud-Est au Nord-Nord-Ouest) et les quatre fronts. Six modèles sont à entrer en banque.
- Écarts connus, à lister et à montrer sur la vue des musoirs sans retoucher les modèles : le mât de `feu_digue_nord` est 6,41 m à l'Est du mât du maître ; l'emprise de `feu_digue_sud` déborde des terres et ouvrages du maître de 163 m² au mieux (plate-forme du modèle de 37 × 23 m pour un musoir large de 20 m), celle de `feu_digue_nord` de 260 m².

## À faire
1. **Remise à la charte** (`outils/monde_3d/banque_remarquables*.py`) : jupe gardée ; les six modèles nouveaux ; l'image du fût de la vigie réduite (décision notée dans l'outil, avec sa date) ; **variante à l'échelle** : quand la hauteur d'un modèle au-dessus de son pied s'écarte de plus d'un quart de celle de l'amer au maître (sommet − sol), l'outil fabrique une variante à l'échelle uniforme, nommée d'après le modèle et la hauteur, et c'est elle qui est posée (seuil `# ESTIME` : il ne doit prendre que le mât de 19 m ; liste chaque variante faite).
2. **Pose** (`generer.py`) : pied à la cote du sol du monde au point du maître. Exception : un modèle dont la fiche met l'origine ailleurs qu'au sol (les deux musoirs : « origine au niveau de la mer du LiDAR », −3,0 m IGN69) va à la cote de sa fiche ramenée au niveau moyen (`nm_ign69` de la fiche de zone). Les fronts Perret : chaque immeuble garde sa cote de pied dans le modèle, l'origine va au sol du monde au centre du groupe.
3. **Contrôles**, sortie réelle dans le compte rendu : ceux de la tâche d'avant (point, cap, place que la bibliothèque donnait à 5 cm, ni en l'air ni sous l'eau), et en plus : par modèle, sol du monde au point moins altitude de sol de la fiche (liste au-delà de 1 m) ; le bas de la jupe sous le sol partout le long du pied ; l'écart de chaque sommet à la cote du maître (au-delà de 1 m listé ; Saint-Joseph admis par ETDEL) ; les foyers des feux des deux musoirs sous le sommet de la tour et dans le modèle ; la pointe du mât de `feu_digue_nord` contre le sommet du maître pour `LHV-LNDMRK-0010` ; le dessus de la plate-forme de chaque musoir contre le dessus de la digue du monde au même endroit ; mémoire vidéo des images, par modèle, avant et après ; triangles et octets par modèle et pour la zone.
4. **Planche** (`build/apercus/le_havre/amers_planche.png`) refaite, tous les remarquables posés côte à côte à la même échelle. **Vues** (`[vues_3d]` de la fiche, seule clé que tu touches) : les trois d'avant refaites, plus les deux musoirs vus de la passe et le front de mer Perret vu de l'eau ; regardées une à une, défauts dits (modèle de musoir qui double ou traverse la digue du monde, immeuble Perret qui flotte ou s'enterre, jupe visible).
5. **Essai** : `banque_remarquables`, `generer`, `donnees_moteur` rejoués deux fois, mêmes empreintes. **Ne recopie rien dans `chantiers\geo_monde`** (Phileas n'affiche pas encore les remarquables) ; ne modifie ni Pytheas ni Phileas. Dis ce qui change dans les données du moteur (balisage, obstacles) pour les deux musoirs.

## Règles
Python de Monde : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis `chantiers\3D`, `PYTHONIOENCODING=utf-8`. Tu ne touches qu'à `outils/monde_3d/`, à la banque (`banque/`) et à `[vues_3d]` de la fiche : ni le maître, ni `outils/monde_s57/`, ni `docs/`. La bibliothèque d'ETDEL n'est que lue. Rien n'est inventé : chaque valeur avec sa source ou `# ESTIME` et sa méthode. Aucun téléchargement. Modèles tiers : source et licence notées au catalogue. En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; aucune mention de l'outil de développement. Le moins de code possible.

## Compte rendu, 35 lignes au plus
Chaque modèle (pied, jupe, cap, triangles, octets, mémoire vidéo, écart du sommet) ; la sortie réelle des contrôles ; ce que tu vois sur la planche et sur chaque vue ; ce qui doit changer ailleurs ; ce qui est douteux ou non vérifié ; ce qui doit entrer dans `docs/30_monde.md`. Écris-le aussi dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_le_havre_amers_choix_3d.md`, terminé par ses références (documents utilisés, puis documents utiles).
