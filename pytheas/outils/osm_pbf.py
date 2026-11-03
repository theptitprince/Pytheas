# ETDEL © 2026 — atelier de zones (J11c) : extrait OpenStreetMap tiré de fichiers .osm.pbf (Geofabrik), au format Overpass
"""Extrait figé d'OpenStreetMap tiré d'extraits régionaux au format PBF (Geofabrik), quand l'API Overpass publique est
saturée (J11c, 03/11/2026 : réponses 502 et 504 répétées des serveurs publics).

    python -m pytheas.outils.osm_pbf --boite LAT_MIN,LON_MIN,LAT_MAX,LON_MAX --ports "a,b,c,d;e,f,g,h"
        --horodatage 2026-11-02T20:21:00Z --sortie ZONE_overpass.json EXTRAIT.osm.pbf [EXTRAIT.osm.pbf ...]

Même sélection que la requête Overpass de la zone (`retenu` : trait de côte, balisage `seamark:*`, ouvrages,
ports, eaux, plages et bancs, ponts, phares, amarrages, écluses ; bâtiments et zones portuaires dans les boîtes des
ports), dans la boîte de la zone ; sortie au format JSON de l'API Overpass (`out body; >; out skel qt;`) : éléments
retenus avec leurs étiquettes, puis tous les nœuds de leurs chemins et les chemins de leurs relations. Le reste de
l'atelier (`pytheas.outils.osm_extrait.lire_overpass`) le lit sans différence.

Format PBF (OpenStreetMap wiki, « PBF Format ») : blocs [longueur sur 4 octets][BlobHeader][Blob zlib] ; blocs
primitifs : table de chaînes, groupes de nœuds denses (identifiants, latitudes, longitudes codés en différences, entiers
« zigzag »), chemins (étiquettes, références en différences), relations (membres en différences). Décodage des entiers
variables vectorisé par numpy ; aucune bibliothèque tierce. Nœuds non denses (rares dans les extraits Geofabrik) lus
aussi.
"""

from __future__ import annotations

import argparse
import json
import struct
import sys
import tomllib
import zlib
from pathlib import Path

import numpy as np

BALISES_HOMME = {"breakwater", "pier", "groyne", "quay", "dyke", "lighthouse", "beacon", "tower", "crane", "chimney",
                 "water_tower", "mast", "silo", "storage_tank", "gantry", "dolphin", "bridge", "flare"}
VOIES_EAU = {"dock", "canal", "lock_gate", "riverbank", "river", "tidal_channel", "fairway"}
NATURELS = {"water", "beach", "sand", "shoal", "wetland", "bare_rock", "cliff", "coastline"}
LANDUSE = {"port", "harbour", "industrial", "railway", "basin"}


def retenu(tags: dict, dans_port: bool) -> bool:
    """Sélection de la requête Overpass de J11c (fichiers requete_<zone>.overpassql)."""
    if not tags:
        return False
    if "seamark:type" in tags or "harbour" in tags or "bridge:structure" in tags or "tower:type" in tags \
            or "mooring" in tags:
        return True
    if tags.get("man_made") in BALISES_HOMME or tags.get("waterway") in VOIES_EAU or tags.get("natural") in NATURELS:
        return True
    if tags.get("amenity") == "ferry_terminal" or tags.get("historic") == "lighthouse" or tags.get("lock") == "yes":
        return True
    if tags.get("place") in ("islet", "island"):
        return True
    if dans_port and ("building" in tags or tags.get("landuse") in LANDUSE):
        return True
    return False


# --- Protobuf minimal -------------------------------------------------------------------------------------------------
def _varint(octets: bytes, i: int) -> tuple[int, int]:
    resultat, decalage = 0, 0
    while True:
        b = octets[i]
        i += 1
        resultat |= (b & 0x7F) << decalage
        if b < 0x80:
            return resultat, i
        decalage += 7


def champs(octets: bytes):
    """(numéro, type, valeur) des champs d'un message protobuf : valeur entière (types 0, 1, 5) ou octets (type 2)."""
    i, n = 0, len(octets)
    while i < n:
        cle, i = _varint(octets, i)
        numero, genre = cle >> 3, cle & 7
        if genre == 0:
            valeur, i = _varint(octets, i)
        elif genre == 2:
            longueur, i = _varint(octets, i)
            valeur = octets[i:i + longueur]
            i += longueur
        elif genre == 1:
            valeur = struct.unpack_from("<q", octets, i)[0]
            i += 8
        elif genre == 5:
            valeur = struct.unpack_from("<i", octets, i)[0]
            i += 4
        else:
            raise ValueError(f"type de champ protobuf {genre} non pris en charge")
        yield numero, genre, valeur


def varints(octets: bytes) -> np.ndarray:
    """Entiers variables empaquetés (non signés, 64 bits), décodés par numpy."""
    if not octets:
        return np.zeros(0, dtype=np.uint64)
    b = np.frombuffer(octets, dtype=np.uint8)
    fins = np.nonzero(b < 0x80)[0]
    debuts = np.concatenate(([0], fins[:-1] + 1))
    rang = np.arange(len(b)) - np.repeat(debuts, fins - debuts + 1)
    valeurs = (b & 0x7F).astype(np.uint64) << (7 * rang).astype(np.uint64)
    return np.add.reduceat(valeurs, debuts)


def zigzag(v: np.ndarray) -> np.ndarray:
    v = v.astype(np.uint64)
    return ((v >> np.uint64(1)).astype(np.int64)) ^ (-(v & np.uint64(1)).astype(np.int64))


def _blocs(chemin: Path):
    with open(chemin, "rb") as fichier:
        while True:
            entete = fichier.read(4)
            if len(entete) < 4:
                return
            taille = struct.unpack(">I", entete)[0]
            genre, taille_donnees = "", 0
            for numero, _, valeur in champs(fichier.read(taille)):
                if numero == 1:
                    genre = valeur.decode()
                elif numero == 3:
                    taille_donnees = valeur
            blob = fichier.read(taille_donnees)
            if genre != "OSMData":
                continue
            brut = None
            for numero, _, valeur in champs(blob):
                if numero == 1:
                    brut = valeur
                elif numero == 3:
                    brut = zlib.decompress(valeur)
            if brut is None:
                raise ValueError(f"{chemin} : bloc compressé autrement que par zlib")
            yield brut


def _bloc_primitif(brut: bytes):
    chaines, groupes = [], []
    granularite, decalage_lat, decalage_lon = 100, 0, 0
    for numero, _, valeur in champs(brut):
        if numero == 1:
            chaines = [s.decode("utf-8") for n, _, s in champs(valeur) if n == 1]
        elif numero == 2:
            groupes.append(valeur)
        elif numero == 17:
            granularite = valeur
        elif numero == 19:
            decalage_lat = valeur
        elif numero == 20:
            decalage_lon = valeur
    return chaines, groupes, granularite, decalage_lat, decalage_lon


class Lecteur:
    def __init__(self, boite: tuple[float, float, float, float], ports: list[tuple[float, float, float, float]],
                 marge: float = 0.15) -> None:
        self.boite = boite
        self.large = (boite[0] - marge, boite[1] - marge, boite[2] + marge, boite[3] + marge)
        self.ports = ports
        self.ids: list[np.ndarray] = []
        self.lats: list[np.ndarray] = []
        self.lons: list[np.ndarray] = []
        self.noeuds_tagues: dict[int, tuple[float, float, dict]] = {}
        self.chemins: dict[int, tuple[np.ndarray, dict]] = {}
        self.relations: dict[int, tuple[list, dict]] = {}
        self.membres_candidats: set[int] = set()

    def _dans(self, lat, lon, boite) -> np.ndarray:
        return (lat >= boite[0]) & (lat <= boite[2]) & (lon >= boite[1]) & (lon <= boite[3])

    def _dans_port(self, lat: float, lon: float) -> bool:
        return any(p[0] <= lat <= p[2] and p[1] <= lon <= p[3] for p in self.ports)

    def lire_noeuds(self, chemin: Path) -> None:
        for brut in _blocs(chemin):
            chaines, groupes, gran, dlat, dlon = _bloc_primitif(brut)
            for groupe in groupes:
                for numero, _, valeur in champs(groupe):
                    if numero == 2:
                        self._denses(valeur, chaines, gran, dlat, dlon)
                    elif numero == 1:
                        self._noeud(valeur, chaines, gran, dlat, dlon)

    def _denses(self, octets: bytes, chaines, gran, dlat, dlon) -> None:
        ids = lat = lon = None
        cles_valeurs = np.zeros(0, dtype=np.uint64)
        for numero, _, valeur in champs(octets):
            if numero == 1:
                ids = np.cumsum(zigzag(varints(valeur)))
            elif numero == 8:
                lat = (np.cumsum(zigzag(varints(valeur))) * gran + dlat) * 1e-9
            elif numero == 9:
                lon = (np.cumsum(zigzag(varints(valeur))) * gran + dlon) * 1e-9
            elif numero == 10:
                cles_valeurs = varints(valeur)
        if ids is None:
            return
        garde = self._dans(lat, lon, self.large)
        self.ids.append(ids[garde])
        self.lats.append(lat[garde])
        self.lons.append(lon[garde])
        if len(cles_valeurs) == 0:
            return
        zeros = np.nonzero(cles_valeurs == 0)[0]
        debut = 0
        dedans = self._dans(lat, lon, self.boite)
        for k, fin in enumerate(zeros):
            if fin > debut and dedans[k]:
                kv = cles_valeurs[debut:fin]
                tags = {chaines[int(kv[m])]: chaines[int(kv[m + 1])] for m in range(0, len(kv) - 1, 2)}
                if retenu(tags, self._dans_port(float(lat[k]), float(lon[k]))):
                    self.noeuds_tagues[int(ids[k])] = (float(lat[k]), float(lon[k]), tags)
            debut = fin + 1

    def _noeud(self, octets: bytes, chaines, gran, dlat, dlon) -> None:
        identifiant, cles, valeurs, lat, lon = 0, [], [], 0, 0
        for numero, _, valeur in champs(octets):
            if numero == 1:
                identifiant = int(zigzag(np.array([valeur]))[0])
            elif numero == 2:
                cles = varints(valeur).tolist()
            elif numero == 3:
                valeurs = varints(valeur).tolist()
            elif numero == 8:
                lat = (int(zigzag(np.array([valeur]))[0]) * gran + dlat) * 1e-9
            elif numero == 9:
                lon = (int(zigzag(np.array([valeur]))[0]) * gran + dlon) * 1e-9
        if not self._dans(np.array([lat]), np.array([lon]), self.large)[0]:
            return
        self.ids.append(np.array([identifiant]))
        self.lats.append(np.array([lat]))
        self.lons.append(np.array([lon]))
        tags = {chaines[int(c)]: chaines[int(v)] for c, v in zip(cles, valeurs)}
        if self._dans(np.array([lat]), np.array([lon]), self.boite)[0] and retenu(tags, self._dans_port(lat, lon)):
            self.noeuds_tagues[identifiant] = (lat, lon, tags)

    def indexer(self) -> None:
        ids = np.concatenate(self.ids) if self.ids else np.zeros(0, dtype=np.int64)
        ordre = np.argsort(ids, kind="stable")
        self.index_ids = ids[ordre]
        self.index_lat = np.concatenate(self.lats)[ordre]
        self.index_lon = np.concatenate(self.lons)[ordre]
        self.ids, self.lats, self.lons = [], [], []

    def positions(self, refs: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        k = np.clip(np.searchsorted(self.index_ids, refs), 0, max(len(self.index_ids) - 1, 0))
        connu = self.index_ids[k] == refs if len(self.index_ids) else np.zeros(len(refs), dtype=bool)
        return connu, self.index_lat[k], self.index_lon[k]

    def lire_relations(self, chemin: Path) -> None:
        """Relations étiquetées d'abord : leurs chemins membres seront gardés à la lecture des chemins."""
        for brut in _blocs(chemin):
            chaines, groupes, _, _, _ = _bloc_primitif(brut)
            for groupe in groupes:
                for numero, _, valeur in champs(groupe):
                    if numero == 4:
                        self._relation(valeur, chaines)
        self.relations = {i: r for i, r in self.relations.items() if retenu(r[1], True)}
        self.membres_candidats = {m["ref"] for membres, _ in self.relations.values() for m in membres
                                  if m["type"] == "way"}

    def lire_chemins(self, chemin: Path) -> None:
        for brut in _blocs(chemin):
            chaines, groupes, _, _, _ = _bloc_primitif(brut)
            for groupe in groupes:
                for numero, _, valeur in champs(groupe):
                    if numero == 3:
                        self._chemin(valeur, chaines)

    def _chemin(self, octets: bytes, chaines) -> None:
        identifiant, cles, valeurs, refs = 0, None, None, None
        for numero, _, valeur in champs(octets):
            if numero == 1:
                identifiant = valeur
            elif numero == 2:
                cles = varints(valeur)
            elif numero == 3:
                valeurs = varints(valeur)
            elif numero == 8:
                refs = np.cumsum(zigzag(varints(valeur)))
        if refs is None or len(refs) == 0:
            return
        tags = {} if cles is None else {chaines[int(c)]: chaines[int(v)] for c, v in zip(cles, valeurs)}
        if identifiant not in self.membres_candidats and not retenu(tags, True):
            return
        connu, lat, lon = self.positions(refs)
        if not connu.any():
            return
        dedans = connu & self._dans(lat, lon, self.boite)
        # Chemin gardé (avec ses références) s'il touche la boîte large : membre éventuel d'une relation retenue.
        self.chemins[identifiant] = (refs, tags if (dedans.any() and retenu(
            tags, self._dans_port(float(np.mean(lat[connu])), float(np.mean(lon[connu]))))) else {"__tags": tags})

    def _relation(self, octets: bytes, chaines) -> None:
        identifiant, cles, valeurs, roles, membres, genres = 0, [], [], [], np.zeros(0), []
        for numero, _, valeur in champs(octets):
            if numero == 1:
                identifiant = valeur
            elif numero == 2:
                cles = varints(valeur).tolist()
            elif numero == 3:
                valeurs = varints(valeur).tolist()
            elif numero == 8:
                roles = varints(valeur).tolist()
            elif numero == 9:
                membres = np.cumsum(zigzag(varints(valeur)))
            elif numero == 10:
                genres = varints(valeur).tolist()
        tags = {chaines[int(c)]: chaines[int(v)] for c, v in zip(cles, valeurs)}
        if not tags:
            return
        liste = [{"type": ("node", "way", "relation")[int(g)], "ref": int(m), "role": chaines[int(r)]}
                 for g, m, r in zip(genres, membres, roles)]
        self.relations[identifiant] = (liste, tags)

    def resultat(self, horodatage: str) -> dict:
        elements = []
        chemins_retenus = {i: (refs, tags) for i, (refs, tags) in self.chemins.items() if "__tags" not in tags}
        relations_retenues = {}
        for i, (membres, tags) in self.relations.items():
            chemins_membres = [m["ref"] for m in membres if m["type"] == "way" and m["ref"] in self.chemins]
            if not chemins_membres:
                continue
            lat = []
            for ref in chemins_membres:
                connu, la, lo = self.positions(self.chemins[ref][0])
                dedans = connu & self._dans(la, lo, self.boite)
                if dedans.any():
                    lat.append((float(np.mean(la[dedans])), float(np.mean(lo[dedans]))))
            if lat and retenu(tags, self._dans_port(*lat[0])):
                relations_retenues[i] = (membres, tags)
        membres_chemins = {m["ref"] for membres, _ in relations_retenues.values() for m in membres
                           if m["type"] == "way" and m["ref"] in self.chemins}
        for i, (lat, lon, tags) in sorted(self.noeuds_tagues.items()):
            elements.append({"type": "node", "id": i, "lat": round(lat, 7), "lon": round(lon, 7), "tags": tags})
        noeuds_requis = set()
        for i in sorted(set(chemins_retenus) | membres_chemins):
            refs, tags = self.chemins[i]
            element = {"type": "way", "id": int(i), "nodes": [int(r) for r in refs]}
            if "__tags" not in tags and tags:
                element["tags"] = tags
            elif i in membres_chemins and tags.get("__tags"):
                element["tags"] = tags["__tags"]
            elements.append(element)
            noeuds_requis.update(int(r) for r in refs)
        for i, (membres, tags) in sorted(relations_retenues.items()):
            elements.append({"type": "relation", "id": int(i), "members": membres, "tags": tags})
        requis = np.array(sorted(noeuds_requis - set(self.noeuds_tagues)), dtype=np.int64)
        connu, lat, lon = self.positions(requis)
        for i, la, lo in zip(requis[connu], lat[connu], lon[connu]):
            elements.append({"type": "node", "id": int(i), "lat": round(float(la), 7), "lon": round(float(lo), 7)})
        return {"version": 0.6, "generator": "Pytheas osm_pbf (extraits Geofabrik)",
                "osm3s": {"timestamp_osm_base": horodatage,
                          "copyright": "The data included in this document is from www.openstreetmap.org. "
                                       "The data is made available under ODbL."},
                "elements": elements}


def main(arguments: list[str] | None = None) -> int:
    analyseur = argparse.ArgumentParser(prog="python -m pytheas.outils.osm_pbf")
    analyseur.add_argument("--boite", required=True, help="lat_min,lon_min,lat_max,lon_max")
    analyseur.add_argument("--ports", default="", help="boîtes des ports (bâtiments, zones portuaires) : a,b,c,d;…")
    analyseur.add_argument("--horodatage", required=True, help="date des données (osm3s.timestamp_osm_base)")
    analyseur.add_argument("--sortie", type=Path, required=True)
    analyseur.add_argument("pbf", type=Path, nargs="+")
    args = analyseur.parse_args(arguments)
    boite = tuple(float(x) for x in args.boite.split(","))
    ports = [tuple(float(x) for x in p.split(",")) for p in args.ports.split(";") if p.strip()]
    lecteur = Lecteur(boite, ports)
    for chemin in args.pbf:
        print(f"nœuds de {chemin.name}", flush=True)
        lecteur.lire_noeuds(chemin)
    lecteur.indexer()
    for chemin in args.pbf:
        print(f"relations de {chemin.name}", flush=True)
        lecteur.lire_relations(chemin)
    for chemin in args.pbf:
        print(f"chemins de {chemin.name}", flush=True)
        lecteur.lire_chemins(chemin)
    resultat = lecteur.resultat(args.horodatage)
    args.sortie.write_text(json.dumps(resultat, ensure_ascii=False, separators=(",", ":")), encoding="utf-8",
                           newline="\n")
    print(f"{args.sortie} : {len(resultat['elements'])} éléments")
    return 0


if __name__ == "__main__":
    sys.exit(main())
