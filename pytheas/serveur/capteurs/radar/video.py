# ETDEL © 2026 — radar : format binaire de la vidéo brute en UDP (codage et décodage)
"""Vidéo brute du radar en UDP, un rayon par datagramme (1 072 octets : sous 1 400, pas de fragmentation IP ; un
datagramme perdu ne coûte qu'un rayon, que le client garde du tour précédent).

Datagramme, petit-boutiste, en-tête de 48 octets (version 1) puis les cases :

| Octets | Type    | Champ             | Contenu                                                                   |
|--------|---------|-------------------|---------------------------------------------------------------------------|
| 0–3    | 4 car.  | magique           | `PYRV`                                                                    |
| 4      | u8      | version           | 1                                                                         |
| 5      | u8      | bits              | bits par case (8)                                                         |
| 6      | u8      | radar             | émetteur-récepteur du navire calculé : 0 TX A, 1 TX B                     |
| 7      | u8      | accord            | indicateur d'accord, 0 à 255 : round(255 × puissance reçue relative)      |
| 8–11   | u32     | balayage          | numéro du tour d'antenne depuis le début de l'exercice                    |
| 12–15  | u32     | pas               | numéro du pas de l'instantané sur lequel le rayon est calculé             |
| 16–23  | f64     | heure             | heure de simulation de cet instantané (s)                                 |
| 24–25  | u16     | gisement          | premier gisement, 1/2048 de tour depuis l'avant, sens horaire             |
| 26–27  | u16     | rayons            | nombre de rayons du datagramme (1)                                        |
| 28–31  | f32     | cap               | cap vrai du navire à cet instantané (rad, [0, 2π[)                        |
| 32–35  | f32     | portée            | distance du bord extérieur de la dernière case (m)                        |
| 36–37  | u16     | cases             | nombre de cases par rayon (1 024)                                         |
| 38–39  | u16     | impulsion         | durée d'impulsion (ns)                                                    |
| 40–43  | f32     | zéro              | dB au-dessus du bruit du code 0                                           |
| 44–47  | f32     | pas_db            | dB par code                                                               |
| 48–    | u8 × n  | cases             | rayons × cases codes, rayon après rayon, de l'antenne vers la portée      |

Niveau d'une case : zéro + code × pas_db, en dB au-dessus de la puissance moyenne du bruit du récepteur.
Indicateur d'accord (barre TUNE, BridgeMaster E UG 3.16) : puissance des échos reçue avec le désaccord en cours
rapportée à celle de l'accord parfait (`antenne.perte_desaccord`) ; 255 : accordé.
"""

from __future__ import annotations

import struct
from dataclasses import dataclass

import numpy as np

MAGIQUE = b"PYRV"
VERSION = 1
ENTETE = struct.Struct("<4sBBBBIIdHHffHHff")        # 48 octets
PORT_VIDEO_DEFAUT = 47302                           # à côté des ports du protocole (TCP 47300, UDP 47301)


@dataclass(frozen=True)
class Rayons:
    """Rayons décodés d'un datagramme."""

    balayage: int
    pas: int
    heure: float
    gisement: int
    cap: float
    portee: float
    impulsion: float              # s
    zero: float
    pas_db: float
    radar: int
    cases: np.ndarray             # (rayons, cases) uint8
    accord: int = 255


def coder(balayage: int, pas: int, heure: float, gisement: int, cap: float, portee: float, impulsion: float,
          zero: float, pas_db: float, cases: np.ndarray, radar: int = 0, accord: int = 255) -> bytes:
    """Datagramme de un ou plusieurs rayons consécutifs (`cases` : (rayons, cases) uint8)."""
    cases = np.ascontiguousarray(cases, dtype=np.uint8)
    rayons, nombre = cases.shape
    entete = ENTETE.pack(MAGIQUE, VERSION, 8, radar, accord, balayage & 0xFFFFFFFF, pas & 0xFFFFFFFF, heure,
                         gisement % 2048, rayons, cap, portee, nombre, int(round(impulsion * 1e9)), zero, pas_db)
    return entete + cases.tobytes()


def decoder(datagramme: bytes) -> Rayons:
    """Rayons d'un datagramme ; ValueError s'il n'est pas de ce format."""
    if len(datagramme) < ENTETE.size:
        raise ValueError("datagramme radar trop court")
    (magique, version, bits, radar, accord, balayage, pas, heure, gisement, rayons, cap, portee, nombre, impulsion,
     zero, pas_db) = ENTETE.unpack_from(datagramme)
    if magique != MAGIQUE or version != VERSION or bits != 8:
        raise ValueError("datagramme radar inconnu (magique, version ou bits)")
    if len(datagramme) != ENTETE.size + rayons * nombre:
        raise ValueError("datagramme radar de longueur fausse")
    cases = np.frombuffer(datagramme, dtype=np.uint8, offset=ENTETE.size).reshape(rayons, nombre)
    return Rayons(balayage, pas, heure, gisement, cap, portee, impulsion * 1e-9, zero, pas_db, radar, cases, accord)
