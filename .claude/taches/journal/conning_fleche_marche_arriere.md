<!-- ETDEL © 2026 — compte rendu : flèche de sens de la vitesse longitudinale -->
# Flèche de sens, marche arrière (copie `chantiers\conning_phileas`, non commité)

## Affichages relevés (état avant)
- `poste/conning.gd:208-209` (panneau tout-en-un, VITESSE FOND / SURFACE) : valeurs sans signe, aucun sens.
- `poste/conning/onglet_conduite.gd:384,386` (onglet CONNING, SOG / STW) : idem. Le pictogramme (l. 347-351) avait déjà ↑ ↓ sur u : inchangé.
- `poste/manoeuvre.gd:343` (SOG, « Ground speeds ») : sans sens. LONGITUDINAL porte déjà FWD / AFT, pictogramme déjà fléché : inchangés.
- `poste/instruments/instrument_loch.gd:60` (touches WATER / GROUND) : flèche arrière seulement ; schéma déjà fléché dans les deux sens.
- `poste/instruments/instrument_gps.gd:77` (SOG) : scalaire GPS, aucune mesure de sens dans cet appareil ; laissé tel quel (comme un GPS réel).
- `passerelle_3d.gd`, `poste.gd` : aucun affichage de vitesse ; vue conning = `conning.gd`.

## Changé
- `socle/unites.gd` : `fleche_longitudinale(m/s)` → « ▲ » / « ▼ » + espace, vide sous 0,05 nd ou NAN (convention ▲ ▼ de l'ECDIS).
- `reseau/protocole.gd` : `EtatNavire.u_eau()` (accesseur de la mesure loch `u_eau`, NAN sans mesure ; aucun changement de protocole).
- `conning.gd`, `onglet_conduite.gd` : fond d'après `u` (u_fond), surface d'après `u_eau`, valeurs sans signe.
- `manoeuvre.gd` : SOG d'après `u`. `instrument_loch.gd` : flèche avant ajoutée aux touches.

## Contrôle
`godot --headless --path . -s res://tests/essai_fleche.gd` (tests/ ignoré par git) : +1, −1, 0, ±0,02, NAN, `u_eau` → RESULTAT OK. Chargement des scripts sans erreur. Rendu hors écran impossible sans fenêtre : pas de capture.

## Flux vérité (tout-en-un) : limite
`mesures` n'est rempli que sur le flux instruments (`client_pytheas.gd:700-701`, `assembler_mesures`) ; le flux `etat` (`protocole.gd:4085-4127`) ne porte que `u` (fond) et `vitesse_surface` (norme, sans signe), pas de `u_eau`. Sur la tout-en-un en vérité : flèche FOND présente (d'après `u`), flèche SURFACE absente. Protocole non touché, à trancher par l'agent principal. Contrôle : cas « vérité culant » ajouté (fond ▼, surface vide) : OK.

## Défauts pris
- Sens du STW d'après `u_eau` du loch (pas de repli sur la vérité : sans mesure, pas de flèche).
- Glyphes ▲▼ : `SystemFont.has_char` renvoie faux en headless (non concluant) ; Windows les fournit par repli de police.

## À voir à l'écran (ETDEL)
Les ▲ ▼ rendent bien dans les cases VITESSE FOND / SURFACE (alignement à droite, pas de tofu) ; SOG / STW de l'onglet ; touches du loch ; en marche arrière (pas −38 %).

## Références
Utilisées : `docs/50_postes.md` § 11.1, § 11.9, « À faire » 0.31.0 ; `poste/ecdis/ecran_ecdis.gd` (`_fleche`, l. 3813). Utiles : `docs/20_instruments.md`, `docs/00_cadre.md` § 4.7.
