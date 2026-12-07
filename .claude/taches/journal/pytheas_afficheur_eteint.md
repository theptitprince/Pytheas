<!-- ETDEL © 2026 — rapport : Pytheas, instrument éteint à son afficheur principal : plus de trame NMEA -->
# Rapport — unité principale éteinte : plus de trame NMEA (agent capteurs, chantier `ecdis`)

## Ce qui bloque, et la solution retenue
`afficheurs_allumes` ne contient que les copies allumées ; tout est éteint au départ. Le serveur ne peut donc pas distinguer « FE-700 dans la cabine mais éteint » de « pas de FE-700 ». Seul le réseau sait quelles fenêtres a la cabine (sessions), or `reseau.py` est hors de mon périmètre. J'ai donc fait ceci :
- la règle est une fonction pure des réglages journalisés ;
- la présence des unités principales est un nouveau réglage de cabine, `unites_principales`, posé par `Monde.poser_reglage`. Il est journalisé (genre `reglage`) et l'outil de rejeu le redépose déjà par son chemin générique : le rejeu redonne les mêmes trames ;
- le réseau doit déclarer ce réglage : correctif proposé plus bas. Sans lui, rien ne change, tout est émis comme avant.

## Fichiers
- `pytheas/serveur/flux.py` : `UNITES_PRINCIPALES`, `REGLAGE_UNITES`, `capteurs_eteints(reglages)`, `declarer_unites_principales(monde, fenetres)`. Filtre dans `Publication.phrases`, qui sert à la fois aux fenêtres de la cabine et à la sortie OpenCPN. Le FA-170 entre aussi dans `_messages_ais`. Les mesures elles-mêmes ne sont pas touchées.
- `docs/20_instruments.md` : § 6.5 (unité principale), § 6.6 (usage), questions ouvertes 58 à 60.

## Règle retenue, instrument par instrument
Une copie est la clé `instrument/<rôle>@<fenêtre>`. Une unité principale présente dont aucune copie n'est allumée coupe les phrases de ses capteurs.

| Instrument | Unité principale | Répétiteurs (éteints : rien ne change) |
|---|---|---|
| sondeur (DPT, DBT) | FE-700 (`fe700`) | onglet ECHO SOUNDER du conning (`sondeur@…`, même scène), RD-50 |
| loch (VBW) | DS-80 (`ds80`) | instrument OpenBridge `loch`, RD-50 |
| GPS 1 et GPS 2 (GGA, RMC, VTG, ZDA) | GP-170 (`gp170`), les deux GPS (Q59) | instrument OpenBridge `gps`, RD-50 |
| AIS (VDO, VDM, émission radio) | FA-170 (`fa170`) (Q60) | — |
| gyro, compas magnétique, anémomètre, clinomètre, barre | aucune dans la cabine : émis comme aujourd'hui | OpenBridge, RD-33, RD-50, indicateurs |
| pilote | NAVIPILOT sans interrupteur ; pilote sur la vérité (`mesures_pilote`) : inchangé | — |

Ce qui ne change pas :
- la vérité, la physique, le pilote, le poste instructeur, le mode labo (flux `etat`) et la tout-en-un (flux `etat`, ni FE-700 ni rôle d'unité principale) ;
- le flux `instruments`.

Sans unité principale déclarée, tout est émis. L'état par défaut d'un afficheur jamais touché est gardé : éteint.

## Correctif proposé à l'agent principal (`reseau.py`, `_publier`, avant `self.flux.publication(...)`)
```python
if cabines and self.salle.etat == EXERCICE_EN_COURS:   # § 6.5 : unités principales des cabines (journalisées)
    fenetres: dict[str, list[str]] = {}
    for session in self._sessions.values():
        if session.role == ROLE_CABINE and session.navire and not session.terminee:
            fenetres.setdefault(session.navire, []).append(session.fenetre)
    declarer_unites_principales(self.exercice.monde, fenetres)
```
Il faut aussi importer `declarer_unites_principales` depuis `pytheas.serveur.flux`. À compléter en même temps :
- l'en-tête de `journaux.py` (l. 46), pour la nouvelle clé `unites_principales` (liste de rôles) ;
- l'en-tête de `monde.py` (l. 125), qui énumère les clés de `reglages_cabines`.

Le protocole ne change pas : le réglage n'est ni publié ni reçu.

## Vérifications
- Aucun test `pytheas` existant ne touche la publication ni les capteurs : aucun n'a été trouvé dans le chantier.
- Contrôle de la règle : `capteurs_eteints({"unites_principales": ["fe700", "gp170"], "afficheurs_allumes": ["sondeur/sondeur@A", "gps/gp170@B"]})` rend `{"sondeur"}`.
- Essai en serveur seul, ports 47320/47321 :
  - lancé avec `--scenario essai_eflexer_petits_fonds --zone essai`, le correctif ci-dessus posé par un lanceur d'essai ;
  - trois fenêtres de cabine : `ecdis`, `fe700` et `conning` ;
  - les phrases ont été comptées à la fenêtre `ecdis` sur 3 s par phase (DPT et DBT : 2 transducteurs à 1 s).

  | Phase | DPT | DBT | GGA |
  |---|---|---|---|
  | départ, FE-700 jamais touché | 0 | 0 | 8 |
  | FE-700 allumé | 6 | 6 | 6 |
  | FE-700 éteint | 0 | 0 | 6 |
  | FE-700 et copie ECHO SOUNDER allumés | 6 | 6 | 6 |
  | copie éteinte, FE-700 allumé | 6 | 6 | 6 |
  | FE-700 éteint, copie allumée | 0 | 0 | 6 |

  Sans le correctif réseau, DPT et DBT sont reçus dans toutes les phases : comportement d'avant. Aucune erreur dans la sortie du serveur. Aucun processus étranger n'a été touché.
- Non essayés : le FA-170 et le GP-170 éteints (même chemin de code), un rejeu réel d'une session journalisée, Phileas.

## Questions (avec leur défaut, dans `docs/20_instruments.md`)
- **58.** Présence déclarée par le réseau, jamais retirée en cours d'exercice : un FE-700 jamais allumé coupe DPT et DBT dès le départ. Défaut : ainsi.
- **59.** Un GP-170 allumé fait émettre les deux GPS. Défaut : tel quel jusqu'à 0.36.0.
- **60.** FA-170 éteint : ni émission radio ni phrases AIS sur le bus. Défaut : tel quel.

## Références
### Documents utilisés
- `.claude/taches/pytheas_afficheur_eteint.md` ; `CLAUDE.md` ; `docs/00_cadre.md` (§ 4.4, § 4.8) ; `docs/20_instruments.md` (§ 6.5, § 6.6, § 6.8, § 6.10).
- Code : `pytheas/serveur/flux.py`, `publication.py`, `monde.py` (`regler_afficheur`, `poser_reglage`), `reseau.py` (`_publier`, `_afficheur`, `flux_session`), `journaux.py`, `pytheas/outils/rejouer.py`, `pytheas/outils/mesure_charge.py` (fenêtres simulées) ; `pytheas/commun/protocole.py`, `nmea.py`.
- Phileas : `poste/conning/conning_onglets.gd` (nom des copies), `poste/appareils/appareil.gd` et `appareil_*.gd` (`INSTRUMENT` de chaque appareil), `reseau/protocole.gd` (`afficheur_allume`).
### Documents utiles
- `docs/recherches/appareils_reels_references.md` (notices Furuno FE-700, DS-80, GP-170, FA-170).
- `pytheas/commun/PROTOCOLE_RESEAU.md` (message `afficheur`, `instruments.navire.afficheurs_allumes`).
