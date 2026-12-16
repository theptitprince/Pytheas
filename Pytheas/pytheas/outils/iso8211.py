# ETDEL © 2026 — format d'échange ISO/IEC 8211 : écriture et lecture des enregistrements DDR et DR (cartes S-57)
"""Encodeur et lecteur minimaux du format ISO/IEC 8211 (« Specification for a data descriptive file for information
interchange »), tel que l'emploie la norme OHI S-57 éd. 3.1 (partie 3, § 7 et annexe A : « ISO/IEC 8211 encapsulation »)
pour les cellules ENC (.000). Bibliothèque standard seulement.

Un fichier 8211 est une suite d'enregistrements logiques :
- le premier, le DDR (« data descriptive record »), décrit chaque champ : étiquette de 4 caractères, contrôles du champ
  (structure : 0 élémentaire, 1 vecteur, 2 tableau ; type : 0 caractères, 1 entier implicite, 5 binaire, 6 mixte),
  nom, noms des sous-champs (descripteur de tableau, « * » en tête pour un champ répétitif) et formats ;
- les suivants, les DR (« data records »), portent les valeurs.
Chaque enregistrement = guide de 24 caractères (longueur, adresse de la zone des champs, carte des entrées) +
répertoire (étiquette, longueur, position de chaque champ) terminé par FT + zone des champs, chaque champ terminé par
FT (0x1E), chaque sous-champ de longueur variable par UT (0x1F).

Formats de sous-champs reconnus (S-57 partie 3, § 7.2.2.1) : A (texte de longueur variable, terminé par UT),
A(n) (texte de n caractères), I(n) et R(n) (entier et réel écrits en ASCII sur n caractères), b1w (entier non signé
binaire de w octets, petit-boutiste), b2w (entier signé), B(n) (champ de n bits, n multiple de 8). Les répétitions
« 2b11 » et « 3A » sont développées.
"""

from __future__ import annotations

import re
import struct
from dataclasses import dataclass, field
from functools import lru_cache

FT = 0x1E          # terminateur de champ (« field terminator »)
UT = 0x1F          # terminateur de sous-champ (« unit terminator »)
TAILLE_GUIDE = 24
TAILLE_ETIQUETTE = 4
CODAGE_TEXTE = "latin-1"      # S-57 : ATTF au niveau lexical 1 (ISO 8859-1), DSSI.AALL = 1

STRUCTURES = {"elementaire": "0", "vecteur": "1", "tableau": "2"}
TYPES = {"caracteres": "0", "entier": "1", "binaire": "5", "mixte": "6"}


class ErreurISO8211(ValueError):
    """Fichier ou valeur non conforme au sous-ensemble d'ISO/IEC 8211 traité ici."""


# --- Formats ---------------------------------------------------------------------------------------------------
_FORMAT = re.compile(r"^(\d*)(A|I|R|B|b)(\((\d+)\)|(\d)(\d))?$")


def developper_formats(formats: str) -> list[str]:
    """« (b11,b14,2b11,3A,2A(8),R(4)) » → ['b11', 'b14', 'b11', 'b11', 'A', 'A', 'A', 'A(8)', 'A(8)', 'R(4)']."""
    texte = formats.strip()
    if texte.startswith("(") and texte.endswith(")"):
        texte = texte[1:-1]
    sortie: list[str] = []
    for morceau in (m.strip() for m in texte.split(",") if m.strip()):
        trouve = re.match(r"^(\d*)(.+)$", morceau)
        compte, code = trouve.group(1), trouve.group(2)
        if not _FORMAT.match(code):
            raise ErreurISO8211(f"format de sous-champ non traité : {morceau!r}")
        sortie.extend([code] * (int(compte) if compte else 1))
    return sortie


_BINAIRES = {"b11": "B", "b12": "H", "b14": "I", "b21": "b", "b22": "h", "b24": "i"}


@lru_cache(maxsize=None)
def _lecture(formats: str) -> tuple[tuple[str, ...], struct.Struct | None]:
    """Codes d'un champ et, si tous ses sous-champs sont binaires de largeur fixe, leur lecture d'un bloc (coordonnées et
    pointeurs, l'essentiel d'une cellule) ; None sinon."""
    codes = tuple(developper_formats(formats)) if formats else ()
    motifs = [_BINAIRES.get(code) or (f"{_largeur_fixe(code)}s" if code[0] == "B" else "") for code in codes]
    return codes, struct.Struct("<" + "".join(motifs)) if motifs and all(motifs) else None


def _largeur_fixe(code: str) -> int | None:
    """Octets occupés par un sous-champ de format `code` ; None pour un texte de longueur variable."""
    if code in ("A", "I", "R"):
        return None
    if code[0] == "b":
        return int(code[2])
    entre = int(code[2:-1])
    return entre // 8 if code[0] == "B" else entre


def encoder_sous_champ(code: str, valeur) -> bytes:
    """Valeur d'un sous-champ selon son format (voir l'en-tête)."""
    if code[0] == "b":
        signe, largeur = code[1], int(code[2])
        motif = {1: "b", 2: "h", 4: "i"}[largeur]
        motif = "<" + (motif if signe == "2" else motif.upper())
        try:
            return struct.pack(motif, int(valeur))
        except struct.error as erreur:
            raise ErreurISO8211(f"{valeur!r} hors des bornes du format {code}") from erreur
    if code[0] == "B":
        octets = bytes(valeur)
        if len(octets) != _largeur_fixe(code):
            raise ErreurISO8211(f"{code} : {len(octets)} octets au lieu de {_largeur_fixe(code)}")
        return octets
    texte = "" if valeur is None else str(valeur)
    octets = texte.encode(CODAGE_TEXTE)
    if UT in octets or FT in octets:
        raise ErreurISO8211(f"terminateur dans un texte : {texte!r}")
    largeur = _largeur_fixe(code)
    if largeur is None:
        return octets + bytes([UT])
    if len(octets) > largeur:
        raise ErreurISO8211(f"{texte!r} trop long pour {code}")
    remplissage = b"0" if code[0] in "IR" and texte.lstrip("-").replace(".", "").isdigit() else b" "
    return octets.rjust(largeur, remplissage) if code[0] in "IR" else octets.ljust(largeur, b" ")


def decoder_sous_champ(code: str, donnees: bytes, position: int) -> tuple[object, int]:
    """(valeur, position suivante) d'un sous-champ lu à `position`."""
    largeur = _largeur_fixe(code)
    if largeur is None:
        fin = position
        while fin < len(donnees) and donnees[fin] not in (UT, FT):
            fin += 1
        valeur = donnees[position:fin].decode(CODAGE_TEXTE)
        suivante = fin + 1 if fin < len(donnees) and donnees[fin] == UT else fin
        return (int(valeur) if code == "I" and valeur.strip() else
                float(valeur) if code == "R" and valeur.strip() else valeur), suivante
    morceau = donnees[position:position + largeur]
    if len(morceau) < largeur:
        raise ErreurISO8211(f"sous-champ {code} tronqué à la position {position}")
    if code[0] == "b":
        motif = {1: "b", 2: "h", 4: "i"}[largeur]
        motif = "<" + (motif if code[1] == "2" else motif.upper())
        return struct.unpack(motif, morceau)[0], position + largeur
    if code[0] == "B":
        return bytes(morceau), position + largeur
    texte = morceau.decode(CODAGE_TEXTE)
    if code[0] == "I":
        return int(texte), position + largeur
    if code[0] == "R":
        return float(texte), position + largeur
    return texte, position + largeur


# --- Définitions des champs ----------------------------------------------------------------------------------
@dataclass(frozen=True)
class DefinitionChamp:
    """Champ décrit dans le DDR : étiquette, nom, sous-champs (« RCNM!RCID », vide pour un champ élémentaire),
    formats (« (b11,b14) »), répétitif (« * » en tête du descripteur), structure et type (voir l'en-tête)."""

    etiquette: str
    nom: str
    sous_champs: tuple[str, ...] = ()
    formats: str = ""
    repetitif: bool = False
    structure: str = "vecteur"
    type_donnees: str = "mixte"
    descripteur_brut: str = ""          # descripteur de tableau du champ 0000 (paires d'étiquettes)

    @property
    def codes(self) -> list[str]:
        return developper_formats(self.formats) if self.formats else []

    def controles(self) -> str:
        """Contrôles du champ (9 caractères, S-57 partie 3 § 7.2.2) : structure, type, « 00 », « ;& », 3 espaces."""
        return STRUCTURES[self.structure] + TYPES[self.type_donnees] + "00;&   "

    def description(self) -> bytes:
        """Champ du DDR qui décrit ce champ."""
        descripteur = self.descripteur_brut or (("*" if self.repetitif else "") + "!".join(self.sous_champs))
        texte = self.controles() + self.nom + chr(UT) + descripteur
        if self.formats:
            texte += chr(UT) + self.formats
        return texte.encode(CODAGE_TEXTE) + bytes([FT])

    def encoder(self, valeurs) -> bytes:
        """Valeurs du champ → octets (FT compris). Champ élémentaire : une valeur ; vecteur : une séquence dans l'ordre
        des sous-champs ; répétitif : une séquence de telles séquences."""
        codes = self.codes
        if not self.sous_champs:
            return encoder_sous_champ(codes[0], valeurs) + bytes([FT])
        lignes = valeurs if self.repetitif else [valeurs]
        sortie = bytearray()
        for ligne in lignes:
            if len(ligne) != len(codes):
                raise ErreurISO8211(f"{self.etiquette} : {len(ligne)} valeurs pour {len(codes)} sous-champs")
            for code, valeur in zip(codes, ligne):
                sortie += encoder_sous_champ(code, valeur)
        return bytes(sortie) + bytes([FT])

    def decoder(self, donnees: bytes) -> list[dict]:
        """Octets d'un champ (FT exclu) → liste de dictionnaires {sous-champ: valeur} (un seul sans répétition)."""
        codes, bloc = _lecture(self.formats)
        if not self.sous_champs:
            return [{"": decoder_sous_champ(codes[0], donnees, 0)[0]}]
        if bloc is not None and len(codes) == len(self.sous_champs) and donnees and len(donnees) % bloc.size == 0:
            if self.repetitif:
                return [dict(zip(self.sous_champs, valeurs)) for valeurs in bloc.iter_unpack(donnees)]
            return [dict(zip(self.sous_champs, bloc.unpack_from(donnees)))]
        lignes: list[dict] = []
        position = 0
        while position < len(donnees):
            ligne = {}
            for nom, code in zip(self.sous_champs, codes):
                ligne[nom], position = decoder_sous_champ(code, donnees, position)
            lignes.append(ligne)
            if not self.repetitif:
                break
        return lignes


# --- Enregistrements -----------------------------------------------------------------------------------------
def _assembler(champs: list[tuple[str, bytes]], guide_ddr: bool) -> bytes:
    """Guide + répertoire + zone des champs d'un enregistrement."""
    longueurs = [len(octets) for _, octets in champs]
    positions, total = [], 0
    for longueur in longueurs:
        positions.append(total)
        total += longueur
    taille_longueur = max(1, len(str(max(longueurs, default=0))))
    taille_position = max(1, len(str(max(positions, default=0))))
    if taille_longueur > 9 or taille_position > 9:
        raise ErreurISO8211("champ trop long pour un répertoire ISO 8211")
    repertoire = b"".join(etiquette.encode("ascii") + str(longueur).zfill(taille_longueur).encode("ascii")
                          + str(position).zfill(taille_position).encode("ascii")
                          for (etiquette, _), longueur, position in zip(champs, longueurs, positions))
    repertoire += bytes([FT])
    adresse = TAILLE_GUIDE + len(repertoire)
    longueur_totale = adresse + total
    if longueur_totale > 99999:
        raise ErreurISO8211(f"enregistrement de {longueur_totale} octets : plus de 99 999")
    carte = f"{taille_longueur}{taille_position}0{TAILLE_ETIQUETTE}"
    if guide_ddr:
        guide = f"{longueur_totale:05d}3LE1 09{adresse:05d} ! {carte}"
    else:
        guide = f"{longueur_totale:05d} D     {adresse:05d}   {carte}"
    assert len(guide) == TAILLE_GUIDE, guide
    return guide.encode("ascii") + repertoire + b"".join(octets for _, octets in champs)


def ecrire_ddr(definitions: list[DefinitionChamp], paires: list[tuple[str, str]]) -> bytes:
    """DDR : champ de contrôle du fichier « 0000 » (paires parent-enfant des étiquettes) puis chaque définition."""
    controle = DefinitionChamp("0000", "", structure="elementaire", type_donnees="caracteres",
                               descripteur_brut="".join(p + e for p, e in paires))
    champs = [("0000", ("0000;&   " + chr(UT) + controle.descripteur_brut).encode("ascii") + bytes([FT]))]
    champs += [(d.etiquette, d.description()) for d in definitions]
    return _assembler(champs, guide_ddr=True)


def ecrire_dr(definitions: dict[str, DefinitionChamp], champs: list[tuple[str, object]]) -> bytes:
    """DR : liste ordonnée de (étiquette, valeurs) encodées selon les définitions du DDR."""
    return _assembler([(etiquette, definitions[etiquette].encoder(valeurs)) for etiquette, valeurs in champs],
                      guide_ddr=False)


# --- Lecture -------------------------------------------------------------------------------------------------
@dataclass
class Enregistrement:
    """DR lu : champs dans l'ordre du fichier, (étiquette, [ {sous-champ: valeur}, ... ])."""

    champs: list[tuple[str, list[dict]]] = field(default_factory=list)

    def champ(self, etiquette: str) -> list[dict] | None:
        for nom, lignes in self.champs:
            if nom == etiquette:
                return lignes
        return None

    def valeur(self, etiquette: str, sous_champ: str):
        lignes = self.champ(etiquette)
        return None if not lignes else lignes[0].get(sous_champ)


def _decouper(octets: bytes, debut: int) -> tuple[str, list[tuple[str, bytes]], int]:
    """(guide, [(étiquette, octets du champ sans FT)], position suivante) de l'enregistrement à `debut`."""
    guide = octets[debut:debut + TAILLE_GUIDE].decode("ascii")
    if len(guide) < TAILLE_GUIDE:
        raise ErreurISO8211(f"guide tronqué à la position {debut}")
    longueur, adresse = int(guide[0:5]), int(guide[12:17])
    taille_longueur, taille_position, taille_etiquette = int(guide[20]), int(guide[21]), int(guide[23])
    entree = taille_etiquette + taille_longueur + taille_position
    champs = []
    position = debut + TAILLE_GUIDE
    while octets[position] != FT:
        texte = octets[position:position + entree].decode("ascii")
        etiquette = texte[:taille_etiquette]
        taille = int(texte[taille_etiquette:taille_etiquette + taille_longueur])
        decalage = int(texte[taille_etiquette + taille_longueur:])
        champ = octets[debut + adresse + decalage:debut + adresse + decalage + taille]
        if not champ or champ[-1] != FT:
            raise ErreurISO8211(f"champ {etiquette} sans terminateur à la position {debut}")
        champs.append((etiquette, champ[:-1]))
        position += entree
    return guide, champs, debut + longueur


def _lire_definition(etiquette: str, octets: bytes) -> DefinitionChamp:
    texte = octets.decode(CODAGE_TEXTE)
    controles, reste = texte[:9], texte[9:]
    morceaux = reste.split(chr(UT))
    nom = morceaux[0]
    descripteur = morceaux[1] if len(morceaux) > 1 else ""
    formats = morceaux[2] if len(morceaux) > 2 else ""
    structure = {v: k for k, v in STRUCTURES.items()}.get(controles[0], "vecteur")
    type_donnees = {v: k for k, v in TYPES.items()}.get(controles[1], "mixte")
    if etiquette == "0000":
        return DefinitionChamp(etiquette, nom, structure="elementaire", type_donnees="caracteres",
                               descripteur_brut=descripteur)
    repetitif = descripteur.startswith("*")
    sous_champs = tuple(s for s in descripteur.lstrip("*").split("!") if s)
    return DefinitionChamp(etiquette, nom, sous_champs, formats, repetitif, structure, type_donnees)


def lire(octets: bytes) -> tuple[dict[str, DefinitionChamp], list[Enregistrement]]:
    """Fichier ISO 8211 → (définitions des champs du DDR, enregistrements DR décodés)."""
    guide, champs, position = _decouper(octets, 0)
    if guide[6] != "L":
        raise ErreurISO8211("le premier enregistrement n'est pas un DDR")
    definitions = {etiquette: _lire_definition(etiquette, donnees) for etiquette, donnees in champs}
    enregistrements = []
    while position < len(octets):
        _, champs, position = _decouper(octets, position)
        enregistrement = Enregistrement()
        for etiquette, donnees in champs:
            definition = definitions.get(etiquette)
            if definition is None:
                raise ErreurISO8211(f"champ {etiquette} absent du DDR")
            enregistrement.champs.append((etiquette, definition.decoder(donnees)))
        enregistrements.append(enregistrement)
    return definitions, enregistrements
