<!-- ETDEL © 2026 — tâche feu_fonds (agent monde_s57) -->
# Feu d'obstacle aérien sur un amer, et refaire_a_neuf dans fonds

Lis d'abord le cadre : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_cadre_30_11.md`. Ta copie : `chantiers\feu_fonds`, branche `chantier/feu_fonds`.

## 1. Feu d'obstacle aérien (outil commun)
Un feu d'obstacle aérien du SHOM (CATLIT 6) porté par un amer doit pouvoir entrer au maître avec sa couleur, son caractère et sa cote, comme les feux d'obstacle de la Hève et des cheminées de Port 2000 (ETDEL, 15/11/2026). Aujourd'hui, `exporteur.manquants` (l. 242-244) exige COLOUR et LITCHR, et `terre.py` ne lit pas la couche `pylons` du feu.
- Cherche le texte de l'arrêté du 23 avril 2018 relatif au balisage des obstacles à la navigation aérienne : couleur, caractère et intensité des feux d'une structure de 100 à 150 m. Légifrance est une source ouverte ; un téléchargement se range sous `Monde\sources\telechargements\<jeu>\`, avec sa ligne au registre et sans compte. Si l'arrêté n'est pas lisible, marque la valeur `# ESTIME` sur le précédent de la Hève.
- Code la règle dans `terre.py` et l'exporteur, pour toutes les zones, sans clé propre à un lieu.
- Essai : un feu CATLIT 6 sur un amer sort avec COLOUR, LITCHR et la cote du foyer sous le sommet.
- Le cas qui l'a fait naître est le pylône de Radicatel, dans seine_aval, qui n'est pas dans ta copie. Prouve sur les zones de ta copie que rien ne change, sauf leurs feux d'obstacle s'ils sont concernés (listés).

## 2. refaire_a_neuf dans fonds
`fonds.py` (fonds --ecraser) réécrit le maitre.gpkg : ses octets changent d'une passe à l'autre à contenu égal. Applique `navigation.refaire_a_neuf` comme `terre.py` le fait depuis 807e8e6. Vérifie aussi `releve_carte.py` (l. 258-269) et `squelette.py` (l. 575), qui réécrivent le maître de la même façon.
- Preuve : `fonds --ecraser` sur le_havre, trois passes enchaînées aux mêmes octets, contenu égal au commit.
