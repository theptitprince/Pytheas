# ETDEL © 2026 — radar du serveur : antenne et émetteur-récepteur, échos depuis le monde, vidéo brute en UDP (§ 6.3)
"""Radar du serveur (J20, étape provisoire) : le serveur est l'antenne et l'émetteur-récepteur d'un radar de navire.

- `antenne.py` : antennes et émetteurs-récepteurs TX A et TX B (valeurs publiées de radars de passerelle bandes X et
  S), diagramme, accord du récepteur, propagation, équation radar, seuil de détection ;
- `grille.py` : grille de hauteurs 2,5D de la zone, fabriquée au chargement dans le processus radar ;
- `echos.py` : échos d'un lot de rayons sur l'instantané du monde (fonctions pures) ;
- `fouillis.py` : fouillis de mer (modèle du NRL, loi K) et de pluie, atténuation par la pluie (fonctions pures) ;
- `video.py` : format binaire de la vidéo brute (codage, décodage) ;
- `processus.py` : processus séparé et son pendant dans le serveur (`ServeurRadar`, rappel du thread physique).

Lancement : à la demande, un radar par fenêtre radar de Phileas, dès qu'elle passe en émission (message `radar`,
`pytheas.serveur.reseau`) ; aucune option du serveur (notice : `installation/NOTICE_RADAR.md`).
"""

from pytheas.serveur.capteurs.radar.processus import Reglages, ServeurRadar
from pytheas.serveur.capteurs.radar.video import PORT_VIDEO_DEFAUT

__all__ = ["PORT_VIDEO_DEFAUT", "Reglages", "ServeurRadar"]
