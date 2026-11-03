# ETDEL © 2026 — atelier : téléchargement et lecture des données de marée (REFMAR, BODC) et des atlas de courants
"""Données de marée et de courants (J12) : téléchargement (une fois, données figées) et lecture en lecture seule.

Sources (aucun compte, aucune connexion, données ouvertes) :

- REFMAR (SHOM, Licence Ouverte 2.0) : observations des marégraphes par le service public de la visionneuse
  data.shom.fr, `https://services.data.shom.fr/maregraphie/observation/json/<id>?sources=<s>&dtStart=…&dtEnd=…`
  (au plus 31 jours par requête, d'où un fichier JSON par mois et par source). Sources (libellés de la visionneuse) :
  1 brutes haute fréquence, 2 brutes temps différé, 3 validées temps différé (10 min), 4 validées horaires (filtre de
  Vondrak, SHOM), 5 brutes horaires. Seules les sources 3 et 4 (validées) sont lues. Hauteurs en mètres au-dessus du
  zéro hydrographique du port, horodatage UTC (vérifié : une requête avec décalage horaire rend des heures UTC, aucune
  heure manquante au passage à l'heure d'été).
- BODC (National Oceanography Centre, réseau britannique des marégraphes, Open Government Licence v3) : serveur
  ERDDAP public `https://erddap.bodc.ac.uk/erddap/tabledap/<jeu>.csv`, valeurs au quart d'heure contrôlées en temps
  différé, rapportées à l'Admiralty Chart Datum (pour Douvres : ACD = ODN − 3,67 m, fiche BODC du marégraphe),
  horodatage UTC. Les valeurs marquées d'un drapeau (M : improbable, N : nulle, etc.) sont écartées.
- Atlas de courants de marée 2D du SHOM (netCDF-4) : lus par `FichierHdf5`, lecteur HDF5 minimal écrit ici (numpy et
  zlib seulement ; h5py n'a pas de roue pour Python 3.15), sous-ensemble suffisant pour ces fichiers : superbloc 0 à
  3, en-têtes d'objets 1 et 2, groupes compacts ou denses (tas fractal, arbre B v2), attributs compacts ou denses,
  types entiers, flottants, chaînes fixes et variables (tas global), stockage contigu, compact ou par morceaux
  (arbre B v1, morceau unique, index implicite, tableau fixe), filtres deflate, shuffle et fletcher32.

Chaque dossier de source a son `source.toml` (titre, lien, licence, citation, date, fichiers avec taille et SHA-256) ;
toute lecture vérifie l'empreinte du fichier lu. Les fichiers téléchargés sont des données non fiables : ils ne sont
que lus (json, csv, octets), jamais exécutés.
"""

from __future__ import annotations

import calendar
import csv
import datetime as dt
import hashlib
import io
import json
import math
import mmap
import time
import tomllib
import zlib
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

URL_REFMAR = "https://services.data.shom.fr/maregraphie/observation/json/{id}?sources={src}&dtStart={d}&dtEnd={f}"
URL_REFMAR_STATIONS = "https://services.data.shom.fr/maregraphie/dl/tidegauges"
URL_BODC = "https://erddap.bodc.ac.uk/erddap/tabledap/{jeu}.csv?time{vars}&time%3E={d}&time%3C{f}"
SOURCES_VALIDEES = (3, 4)
LIBELLES_SOURCES = {1: "brutes haute fréquence", 2: "brutes temps différé", 3: "validées temps différé",
                    4: "validées horaires", 5: "brutes horaires"}
AGENT = "Pytheas-atelier/1.0 (donnees ouvertes)"


class ErreurDonneesMaree(ValueError):
    pass


# ---------------------------------------------------------------------------------------------------------------------
# Empreintes et source.toml
# ---------------------------------------------------------------------------------------------------------------------

def sha256(chemin: Path) -> str:
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def lire_source(dossier: Path) -> dict:
    chemin = Path(dossier) / "source.toml"
    if not chemin.is_file():
        raise ErreurDonneesMaree(f"{chemin} absent")
    with open(chemin, "rb") as f:
        return tomllib.load(f)


def verifier_fichier(dossier: Path, nom: str, source: dict | None = None) -> Path:
    """Chemin de `nom` (relatif au dossier) après vérification de sa taille et de son SHA-256 dans source.toml."""
    dossier = Path(dossier)
    source = lire_source(dossier) if source is None else source
    entrees = {e["nom"]: e for e in source.get("fichiers", [])}
    if nom not in entrees:
        raise ErreurDonneesMaree(f"{nom} n'est pas déclaré dans {dossier / 'source.toml'}")
    chemin = dossier / nom
    if not chemin.is_file():
        raise ErreurDonneesMaree(f"{chemin} absent")
    if chemin.stat().st_size != int(entrees[nom]["taille"]) or sha256(chemin) != entrees[nom]["sha256"]:
        raise ErreurDonneesMaree(f"{chemin} : taille ou empreinte différente de source.toml")
    return chemin


def _chaine_toml(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


def ecrire_source(dossier: Path, role: str, entetes: dict[str, str], fichiers: list[dict],
                  autres: dict[str, str] | None = None) -> Path:
    """Écrit source.toml (en-tête ETDEL, champs texte, liste des fichiers)."""
    lignes = [f"# ETDEL © 2026 — {role}"]
    for cle, val in entetes.items():
        lignes.append(f"{cle} = {_chaine_toml(val)}")
    for cle, val in (autres or {}).items():
        lignes.append(f"{cle} = {_chaine_toml(val)}")
    lignes.append("fichiers = [")
    for e in sorted(fichiers, key=lambda x: x["nom"]):
        lignes.append(f"    {{ nom = {_chaine_toml(e['nom'])}, taille = {int(e['taille'])}, "
                      f"sha256 = {_chaine_toml(e['sha256'])} }},")
    lignes.append("]")
    chemin = Path(dossier) / "source.toml"
    chemin.write_text("\n".join(lignes) + "\n", encoding="utf-8", newline="\n")
    return chemin


def inventaire(dossier: Path, motifs: tuple[str, ...]) -> list[dict]:
    """Fichiers du dossier (motifs glob relatifs) avec taille et SHA-256."""
    dossier = Path(dossier)
    res = []
    for motif in motifs:
        for p in sorted(dossier.glob(motif)):
            if p.is_file() and p.name != "source.toml":
                res.append({"nom": p.relative_to(dossier).as_posix(), "taille": p.stat().st_size, "sha256": sha256(p)})
    return res


# ---------------------------------------------------------------------------------------------------------------------
# Temps
# ---------------------------------------------------------------------------------------------------------------------

def instant(texte: str) -> float:
    """« AAAA-MM-JJ » ou « AAAA-MM-JJTHH:MM[:SS] » (UTC) → secondes Unix."""
    texte = texte.strip().rstrip("Z")
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M", "%Y-%m-%d", "%Y/%m/%d %H:%M:%S"):
        try:
            return float(calendar.timegm(dt.datetime.strptime(texte, fmt).timetuple()))
        except ValueError:
            continue
    raise ErreurDonneesMaree(f"date illisible : {texte!r}")


def date_texte(t: float) -> str:
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _mois(t0: float, t1: float) -> list[tuple[int, int]]:
    d = dt.datetime.fromtimestamp(t0, dt.timezone.utc)
    a, m = d.year, d.month
    res = []
    while calendar.timegm((a, m, 1, 0, 0, 0)) < t1:
        res.append((a, m))
        a, m = (a + 1, 1) if m == 12 else (a, m + 1)
    return res


# ---------------------------------------------------------------------------------------------------------------------
# REFMAR
# ---------------------------------------------------------------------------------------------------------------------

class _Absent(Exception):
    pass


def _get(url: str, delai: float = 120.0, absent_si_404: bool = False) -> bytes:
    """GET HTTPS (bibliothèque standard : urllib), quatre essais."""
    import urllib.error
    import urllib.request

    erreur = ""
    for essai in range(4):
        try:
            requete = urllib.request.Request(url, headers={"User-Agent": AGENT})
            with urllib.request.urlopen(requete, timeout=delai) as r:
                if r.status == 200:
                    return r.read()
                erreur = f"HTTP {r.status}"
        except urllib.error.HTTPError as e:
            if e.code == 404 and absent_si_404:
                raise _Absent() from None
            erreur = str(e)
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            erreur = str(e)
        time.sleep(2.0 * (essai + 1))
    raise ErreurDonneesMaree(f"téléchargement impossible : {url} ({erreur})")


def nom_fichier_refmar(station: str, source: int, annee: int, mois: int) -> str:
    return f"{station}/src{source}_{annee:04d}-{mois:02d}.json"


def telecharger_refmar(dossier: Path, station: str, identifiant: int, source: int, debut: str, fin: str,
                       journal=print) -> list[str]:
    """Télécharge les observations d'un marégraphe REFMAR, mois par mois, dans `dossier/<station>/`. Un fichier déjà
    présent n'est pas re-téléchargé (données figées). Rend les noms relatifs écrits."""
    if source not in LIBELLES_SOURCES:
        raise ErreurDonneesMaree(f"source REFMAR inconnue : {source}")
    dossier = Path(dossier)
    noms = []
    for a, m in _mois(instant(debut), instant(fin)):
        nom = nom_fichier_refmar(station, source, a, m)
        chemin = dossier / nom
        if not chemin.is_file():
            am, mm = (a + 1, 1) if m == 12 else (a, m + 1)
            url = URL_REFMAR.format(id=identifiant, src=source, d=f"{a:04d}-{m:02d}-01T00:00:00Z",
                                    f=f"{am:04d}-{mm:02d}-01T00:00:00Z")
            contenu = _get(url)
            json.loads(contenu)  # contrôle de forme seulement
            chemin.parent.mkdir(parents=True, exist_ok=True)
            chemin.write_bytes(contenu)
            journal(f"  {nom} : {len(contenu)} octets")
            time.sleep(0.3)
        noms.append(nom)
    return noms


def lire_refmar(dossier: Path, station: str, debut: str, fin: str, sources: tuple[int, ...] = (4,),
                source_toml: dict | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Observations validées d'un marégraphe REFMAR entre debut (inclus) et fin (exclu) : (t_unix, hauteur au-dessus du
    ZH). Plusieurs sources : la première de la liste qui donne une valeur à un instant l'emporte. Les trous restent
    des trous (aucune interpolation) ; les instants en double sont écartés."""
    for s in sources:
        if s not in SOURCES_VALIDEES:
            raise ErreurDonneesMaree(f"source REFMAR {s} non validée : seules 3 et 4 sont lues")
    dossier = Path(dossier)
    source_toml = lire_source(dossier) if source_toml is None else source_toml
    t0, t1 = instant(debut), instant(fin)
    vus: dict[float, float] = {}
    for s in sources:
        for a, m in _mois(t0, t1):
            nom = nom_fichier_refmar(station, s, a, m)
            chemin = verifier_fichier(dossier, nom, source_toml)
            donnees = json.loads(chemin.read_bytes())
            for e in donnees.get("data", []):
                if int(e.get("idsource", s)) != s:
                    continue
                t = instant(str(e["timestamp"]))
                val = e.get("value")
                if val is None or not (t0 <= t < t1) or t in vus:
                    continue
                v = float(val)
                if math.isfinite(v):
                    vus[t] = v
    if not vus:
        return np.zeros(0), np.zeros(0)
    t = np.array(sorted(vus))
    return t, np.array([vus[x] for x in t])


# ---------------------------------------------------------------------------------------------------------------------
# BODC (ERDDAP)
# ---------------------------------------------------------------------------------------------------------------------

def nom_fichier_bodc(station: str, annee: int, mois: int) -> str:
    return f"{station}/{annee:04d}-{mois:02d}.csv"


def telecharger_bodc(dossier: Path, station: str, jeu: str, variables: tuple[str, ...], debut: str, fin: str,
                     journal=print) -> list[str]:
    """Télécharge les valeurs d'un marégraphe britannique (ERDDAP du BODC), mois par mois, en CSV : colonnes time
    puis, pour chaque variable, sa valeur et son drapeau (F<variable>)."""
    dossier = Path(dossier)
    noms = []
    for a, m in _mois(instant(debut), instant(fin)):
        nom = nom_fichier_bodc(station, a, m)
        chemin = dossier / nom
        if not chemin.is_file():
            am, mm = (a + 1, 1) if m == 12 else (a, m + 1)
            colonnes = "".join(f"%2C{v}%2CF{v}" for v in variables)
            url = URL_BODC.format(jeu=jeu, vars=colonnes, d=f"{a:04d}-{m:02d}-01T00%3A00%3A00Z",
                                  f=f"{am:04d}-{mm:02d}-01T00%3A00%3A00Z")
            try:
                contenu = _get(url, delai=300.0, absent_si_404=True)
            except _Absent:
                # ERDDAP répond 404 à une requête sans résultat : mois sans donnée, fichier d'en-tête seul.
                entete = ",".join(f"{v},F{v}" for v in variables)
                unites = ",".join("m," for _ in variables)
                contenu = f"time,{entete}\nUTC,{unites}\n".encode("ascii")
            if not contenu.startswith(b"time,"):
                raise ErreurDonneesMaree(f"réponse inattendue du BODC pour {nom}")
            chemin.parent.mkdir(parents=True, exist_ok=True)
            chemin.write_bytes(contenu)
            journal(f"  {nom} : {len(contenu)} octets")
            time.sleep(0.3)
        noms.append(nom)
    return noms


def lire_bodc(dossier: Path, station: str, debut: str, fin: str, decalage_zh: float = 0.0,
              source_toml: dict | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Valeurs d'un marégraphe britannique entre debut et fin : (t_unix, hauteur au-dessus du ZH du port). Les
    valeurs sont au-dessus de l'Admiralty Chart Datum ; `decalage_zh` (m) est ajouté si le ZH retenu en diffère.
    Plusieurs capteurs (paires valeur, drapeau) : la première valeur finie sans drapeau de qualité l'emporte ; une
    valeur marquée d'un drapeau (M improbable, N nulle, etc.) est écartée."""
    dossier = Path(dossier)
    source_toml = lire_source(dossier) if source_toml is None else source_toml
    t0, t1 = instant(debut), instant(fin)
    vus: dict[float, float] = {}
    for a, m in _mois(t0, t1):
        chemin = verifier_fichier(dossier, nom_fichier_bodc(station, a, m), source_toml)
        lecteur = csv.reader(io.StringIO(chemin.read_text(encoding="utf-8")))
        entete = next(lecteur, None)
        next(lecteur, None)  # unités
        if not entete or entete[0] != "time" or len(entete) < 3:
            raise ErreurDonneesMaree(f"{chemin} : en-tête inattendu")
        for ligne in lecteur:
            if len(ligne) < 3:
                continue
            v = None
            for k in range(1, len(ligne) - 1, 2):
                if ligne[k + 1].strip().strip("'"):
                    continue
                try:
                    x = float(ligne[k])
                except ValueError:
                    continue
                if math.isfinite(x):
                    v = x
                    break
            if v is None:
                continue
            t = instant(ligne[0][:19])
            if t0 <= t < t1 and t not in vus:
                vus[t] = v + decalage_zh
    if not vus:
        return np.zeros(0), np.zeros(0)
    t = np.array(sorted(vus))
    return t, np.array([vus[x] for x in t])


def lire_observations(dossier_telechargements: Path, port: dict, debut: str, fin: str) -> tuple[np.ndarray, np.ndarray]:
    """Lecture selon la déclaration d'un port de la section [maree] : `source` (dossier), `format` (« refmar » ou
    « bodc »), `station`, `sources_refmar` (REFMAR) ou `decalage_zh` (BODC)."""
    dossier = Path(dossier_telechargements) / port["source"]
    fmt = port.get("format", "refmar")
    if fmt == "refmar":
        return lire_refmar(dossier, port["station"], debut, fin, tuple(port.get("sources_refmar", (4,))))
    if fmt == "bodc":
        return lire_bodc(dossier, port["station"], debut, fin, float(port.get("decalage_zh", 0.0)))
    raise ErreurDonneesMaree(f"format d'observations inconnu : {fmt!r}")


# ---------------------------------------------------------------------------------------------------------------------
# Lecteur HDF5 minimal (netCDF-4)
# ---------------------------------------------------------------------------------------------------------------------

_SIGNATURE_HDF5 = b"\x89HDF\r\n\x1a\n"
_INDEFINI = 0xFFFFFFFFFFFFFFFF


class ErreurHdf5(ErreurDonneesMaree):
    pass


def _ent(b, debut: int, n: int) -> int:
    return int.from_bytes(b[debut:debut + n], "little")


class FichierHdf5:
    """Lecture seule d'un fichier HDF5 (sous-ensemble décrit en tête du module).

    f = FichierHdf5(chemin) ; f.racine.liens() → {nom: adresse} ; f.racine["u"].lire() → np.ndarray ;
    f.racine.attributs() → {nom: valeur}."""

    def __init__(self, chemin: Path) -> None:
        self._fichier = open(chemin, "rb")
        try:
            self._m = mmap.mmap(self._fichier.fileno(), 0, access=mmap.ACCESS_READ)
        except ValueError:
            self._fichier.close()
            raise ErreurHdf5(f"{chemin} : fichier vide")
        m = self._m
        if m[:8] != _SIGNATURE_HDF5:
            self.fermer()
            raise ErreurHdf5(f"{chemin} : pas un fichier HDF5")
        v = m[8]
        if v in (0, 1):
            self.so, self.sl = m[13], m[14]
            p = 24 + (4 if v == 1 else 0) + 4 * self.so
            adresse_racine = self._off(p + self.so)
        elif v in (2, 3):
            self.so, self.sl = m[9], m[10]
            adresse_racine = self._off(12 + 3 * self.so)
        else:
            self.fermer()
            raise ErreurHdf5(f"superbloc version {v} non lue")
        self._tas: dict[int, dict] = {}
        self.racine = Objet(self, adresse_racine, "/")

    def fermer(self) -> None:
        try:
            self._m.close()
        except Exception:
            pass
        self._fichier.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.fermer()

    # -- primitives
    def _off(self, p: int) -> int:
        return _ent(self._m, p, self.so)

    def _lng(self, p: int) -> int:
        return _ent(self._m, p, self.sl)

    def _octets(self, p: int, n: int) -> bytes:
        if p < 0 or p + n > len(self._m):
            raise ErreurHdf5("lecture hors du fichier")
        return self._m[p:p + n]

    def _signature(self, p: int, sig: bytes) -> None:
        if self._octets(p, 4) != sig:
            raise ErreurHdf5(f"signature {sig!r} attendue à {p}")

    # -- en-têtes d'objets
    def messages(self, adr: int) -> list[tuple[int, bytes]]:
        m = self._m
        res: list[tuple[int, bytes]] = []
        if self._octets(adr, 4) == b"OHDR":
            if m[adr + 4] != 2:
                raise ErreurHdf5("en-tête d'objet OHDR de version inconnue")
            fl = m[adr + 5]
            p = adr + 6 + (16 if fl & 0x20 else 0) + (4 if fl & 0x10 else 0)
            nb = 1 << (fl & 3)
            taille = _ent(m, p, nb)
            p += nb
            co = 2 if fl & 0x04 else 0
            blocs = [(p, p + taille)]
            while blocs:
                d, f = blocs.pop(0)
                q = d
                while q + 4 + co <= f:
                    t = m[q]
                    s = _ent(m, q + 1, 2)
                    q += 4 + co
                    data = self._octets(q, s)
                    q += s
                    if t == 0x10:
                        a, lg = _ent(data, 0, self.so), _ent(data, self.so, self.sl)
                        self._signature(a, b"OCHK")
                        blocs.append((a + 4, a + lg - 4))
                    elif t != 0:
                        res.append((t, data))
        else:
            if m[adr] != 1:
                raise ErreurHdf5(f"en-tête d'objet de version {m[adr]} non lu")
            taille = _ent(m, adr + 8, 4)
            blocs = [(adr + 16, adr + 16 + taille)]
            while blocs:
                d, f = blocs.pop(0)
                q = d
                while q + 8 <= f:
                    t = _ent(m, q, 2)
                    s = _ent(m, q + 2, 2)
                    q += 8
                    data = self._octets(q, s)
                    q += s
                    if t == 0x10:
                        a, lg = _ent(data, 0, self.so), _ent(data, self.so, self.sl)
                        blocs.append((a, a + lg))
                    elif t != 0:
                        res.append((t, data))
        return res

    # -- arbre B version 2 : tous les enregistrements
    def enregistrements_arbre_b2(self, adr: int) -> list[bytes]:
        m = self._m
        self._signature(adr, b"BTHD")
        taille_noeud = _ent(m, adr + 6, 4)
        taille_enr = _ent(m, adr + 10, 2)
        profondeur = _ent(m, adr + 12, 2)
        p = adr + 16
        racine = self._off(p)
        nrec_racine = _ent(m, p + self.so, 2)
        if racine == _INDEFINI or nrec_racine == 0:
            return []

        def taille_codage(x: int) -> int:
            return (max(x, 1).bit_length() - 1) // 8 + 1

        max_nrec = [(taille_noeud - 10) // taille_enr]
        cum_max = [max_nrec[0]]
        cum_taille = [0]
        taille_nrec = taille_codage(max_nrec[0])
        for u in range(1, profondeur + 1):
            ptr = self.so + taille_nrec + (cum_taille[u - 1] if u > 1 else 0)
            mx = (taille_noeud - (10 + ptr)) // (taille_enr + ptr)
            max_nrec.append(mx)
            cum_max.append((mx + 1) * cum_max[u - 1] + mx)
            cum_taille.append(taille_codage(cum_max[u]))

        res: list[bytes] = []

        def noeud(a: int, nrec: int, prof: int) -> None:
            if prof == 0:
                self._signature(a, b"BTLF")
                q = a + 6
                for _ in range(nrec):
                    res.append(self._octets(q, taille_enr))
                    q += taille_enr
                return
            self._signature(a, b"BTIN")
            q = a + 6
            for _ in range(nrec):
                res.append(self._octets(q, taille_enr))
                q += taille_enr
            for _ in range(nrec + 1):
                enfant = self._off(q)
                q += self.so
                n_enfant = _ent(m, q, taille_nrec)
                q += taille_nrec
                if prof > 1:
                    q += cum_taille[prof - 1]
                noeud(enfant, n_enfant, prof - 1)

        noeud(racine, nrec_racine, profondeur)
        return res

    # -- tas fractal
    def _entete_tas(self, adr: int) -> dict:
        if adr in self._tas:
            return self._tas[adr]
        m = self._m
        self._signature(adr, b"FRHP")
        p = adr + 5
        id_len = _ent(m, p, 2)
        filtres = _ent(m, p + 2, 2)
        drapeaux = m[p + 4]
        max_objet = _ent(m, p + 5, 4)
        p += 9
        p += self.sl + self.so + self.sl + self.so + 8 * self.sl
        largeur = _ent(m, p, 2)
        p += 2
        depart = self._lng(p)
        p += self.sl
        max_direct = self._lng(p)
        p += self.sl
        max_tas_bits = _ent(m, p, 2)
        p += 4
        racine = self._off(p)
        p += self.so
        lignes = _ent(m, p, 2)
        taille_off = (max_tas_bits + 7) // 8
        bits_direct = max_direct.bit_length() - 1
        taille_len = min((bits_direct + 7) // 8, (max(max_objet, 1).bit_length() - 1) // 8 + 1)
        e = dict(id_len=id_len, filtres=filtres, drapeaux=drapeaux, largeur=largeur, depart=depart,
                 max_direct=max_direct, racine=racine, lignes=lignes, taille_off=taille_off, taille_len=taille_len,
                 lignes_directes_max=bits_direct - (depart.bit_length() - 1) + 2)
        self._tas[adr] = e
        return e

    def _blocs_directs(self, adr_tas: int) -> list[tuple[int, int, int]]:
        """(décalage dans le tas, taille, adresse) de chaque bloc direct du tas."""
        e = self._entete_tas(adr_tas)
        if e["filtres"]:
            raise ErreurHdf5("tas fractal filtré non lu")
        if e["lignes"] == 0:
            return [(0, e["depart"], e["racine"])]
        a = e["racine"]
        self._signature(a, b"FHIB")
        q = a + 5 + self.so + e["taille_off"]
        blocs = []
        decalage = 0
        for r in range(e["lignes"]):
            taille = e["depart"] * (1 << max(0, r - 1))
            if r >= e["lignes_directes_max"]:
                raise ErreurHdf5("tas fractal à blocs indirects imbriqués non lu")
            for _ in range(e["largeur"]):
                adresse = self._off(q)
                q += self.so
                if adresse != _INDEFINI:
                    blocs.append((decalage, taille, adresse))
                decalage += taille
        return blocs

    def objet_tas(self, adr_tas: int, ident: bytes) -> bytes:
        e = self._entete_tas(adr_tas)
        genre = (ident[0] >> 4) & 0x3
        if genre == 2:  # objet minuscule, dans l'identifiant
            longueur = (ident[0] & 0x0F) + 1
            return bytes(ident[1:1 + longueur])
        if genre != 0:
            raise ErreurHdf5("objet de tas fractal « énorme » non lu")
        off = _ent(ident, 1, e["taille_off"])
        lg = _ent(ident, 1 + e["taille_off"], e["taille_len"])
        for debut, taille, adresse in self._blocs_directs(adr_tas):
            if debut <= off < debut + taille:
                self._signature(adresse, b"FHDB")
                return self._octets(adresse + (off - debut), lg)
        raise ErreurHdf5("objet introuvable dans le tas fractal")

    # -- tas global (chaînes de longueur variable)
    def objet_tas_global(self, adr_collection: int, indice: int) -> bytes:
        self._signature(adr_collection, b"GCOL")
        taille = self._lng(adr_collection + 8)
        q = adr_collection + 8 + self.sl
        fin = adr_collection + taille
        while q + 8 + self.sl <= fin:
            idx = _ent(self._m, q, 2)
            lg = self._lng(q + 8)
            if idx == 0:
                break
            if idx == indice:
                return self._octets(q + 8 + self.sl, lg)
            q += 8 + self.sl + ((lg + 7) // 8) * 8
        raise ErreurHdf5("objet introuvable dans le tas global")


@dataclass(frozen=True)
class TypeHdf5:
    classe: int
    taille: int
    dtype: np.dtype | None
    chaine_variable: bool = False


def _type(data: bytes) -> tuple[TypeHdf5, int]:
    """Message de type (classe 0, 1, 3, 9) → (type, longueur lue)."""
    classe = data[0] & 0x0F
    bits = data[1] | (data[2] << 8) | (data[3] << 16)
    taille = _ent(data, 4, 4)
    if classe == 0:
        ordre = ">" if bits & 1 else "<"
        return TypeHdf5(0, taille, np.dtype(f"{ordre}{'i' if bits & 8 else 'u'}{taille}")), 12
    if classe == 1:
        ordre = ">" if bits & 1 else "<"
        return TypeHdf5(1, taille, np.dtype(f"{ordre}f{taille}")), 20
    if classe == 3:
        return TypeHdf5(3, taille, np.dtype(f"S{taille}")), 8
    if classe == 9:
        base, n = _type(data[8:])
        return TypeHdf5(9, taille, None, chaine_variable=(bits & 0x0F) == 1), 8 + n
    raise ErreurHdf5(f"classe de type HDF5 {classe} non lue")


def _espace(data: bytes, sl: int) -> tuple[int, ...]:
    version = data[0]
    rang = data[1]
    if version == 1:
        p = 8
    elif version == 2:
        if data[3] == 2:
            return (0,)
        p = 4
    else:
        raise ErreurHdf5(f"espace de données version {version} non lu")
    return tuple(_ent(data, p + i * sl, sl) for i in range(rang))


class Objet:
    """Groupe ou variable d'un fichier HDF5."""

    def __init__(self, fichier: FichierHdf5, adresse: int, nom: str) -> None:
        self.f = fichier
        self.adresse = adresse
        self.nom = nom
        self._msgs = fichier.messages(adresse)

    def _messages(self, t: int) -> list[bytes]:
        return [d for (tt, d) in self._msgs if tt == t]

    # -- liens
    def liens(self) -> dict[str, int]:
        f = self.f
        res: dict[str, int] = {}
        for d in self._messages(0x06):
            nom, adr = self._decoder_lien(d)
            if adr is not None:
                res[nom] = adr
        for d in self._messages(0x02):
            fl = d[1]
            p = 2 + (8 if fl & 1 else 0)
            tas = _ent(d, p, f.so)
            arbre = _ent(d, p + f.so, f.so)
            if tas == _INDEFINI:
                continue
            for enr in f.enregistrements_arbre_b2(arbre):
                ident = enr[4:4 + f._entete_tas(tas)["id_len"]]
                nom, adr = self._decoder_lien(f.objet_tas(tas, ident))
                if adr is not None:
                    res[nom] = adr
        if self._messages(0x11):
            raise ErreurHdf5("groupe à table de symboles (ancien format) non lu")
        return res

    def _decoder_lien(self, d: bytes) -> tuple[str, int | None]:
        fl = d[1]
        p = 2
        genre = 0
        if fl & 0x08:
            genre = d[p]
            p += 1
        if fl & 0x04:
            p += 8
        if fl & 0x10:
            p += 1
        n = 1 << (fl & 3)
        lg = _ent(d, p, n)
        p += n
        nom = d[p:p + lg].decode("utf-8")
        p += lg
        if genre != 0:
            return nom, None
        return nom, _ent(d, p, self.f.so)

    def __getitem__(self, nom: str) -> "Objet":
        liens = self.liens()
        if nom not in liens:
            raise KeyError(nom)
        return Objet(self.f, liens[nom], nom)

    def __contains__(self, nom: str) -> bool:
        return nom in self.liens()

    # -- attributs
    def attributs(self) -> dict[str, object]:
        f = self.f
        res: dict[str, object] = {}
        for d in self._messages(0x0C):
            nom, val = self._decoder_attribut_tolerant(d)
            res[nom] = val
        for d in self._messages(0x15):
            fl = d[1]
            p = 2 + (2 if fl & 1 else 0)
            tas = _ent(d, p, f.so)
            arbre = _ent(d, p + f.so, f.so)
            if tas == _INDEFINI:
                continue
            id_len = f._entete_tas(tas)["id_len"]
            for enr in f.enregistrements_arbre_b2(arbre):
                nom, val = self._decoder_attribut_tolerant(f.objet_tas(tas, enr[:id_len]))
                res[nom] = val
        return res

    def _decoder_attribut_tolerant(self, d: bytes) -> tuple[str, object]:
        """Attribut décodé ; type non lu (références, types composés des dimensions netCDF) → None."""
        try:
            return self._decoder_attribut(d)
        except ErreurHdf5:
            version = d[0]
            n_nom = _ent(d, 2, 2)
            p = 8 + (1 if version == 3 else 0)
            return d[p:p + n_nom].split(b"\0")[0].decode("utf-8", "replace"), None

    def _decoder_attribut(self, d: bytes) -> tuple[str, object]:
        version = d[0]
        n_nom = _ent(d, 2, 2)
        n_type = _ent(d, 4, 2)
        n_esp = _ent(d, 6, 2)
        if version == 1:
            def arrondi(x):
                return ((x + 7) // 8) * 8
            p = 8
            nom = d[p:p + n_nom].split(b"\0")[0].decode("utf-8")
            p += arrondi(n_nom)
            typ, _ = _type(d[p:p + n_type])
            p += arrondi(n_type)
            forme = _espace(d[p:p + n_esp], self.f.sl)
            p += arrondi(n_esp)
        elif version in (2, 3):
            p = 8 + (1 if version == 3 else 0)
            nom = d[p:p + n_nom].split(b"\0")[0].decode("utf-8")
            p += n_nom
            typ, _ = _type(d[p:p + n_type])
            p += n_type
            forme = _espace(d[p:p + n_esp], self.f.sl)
            p += n_esp
        else:
            raise ErreurHdf5(f"attribut version {version} non lu")
        n = int(np.prod(forme)) if forme else 1
        brut = d[p:]
        if typ.classe == 9:
            if not typ.chaine_variable:
                raise ErreurHdf5("séquence de longueur variable non lue")
            vals = []
            for i in range(n):
                q = i * (4 + self.f.so + 4)
                coll = _ent(brut, q + 4, self.f.so)
                idx = _ent(brut, q + 4 + self.f.so, 4)
                vals.append(self.f.objet_tas_global(coll, idx).decode("utf-8", "replace") if coll else "")
            return nom, vals[0] if n == 1 and not forme else vals
        tab = np.frombuffer(brut[:n * typ.taille], dtype=typ.dtype, count=n)
        if typ.classe == 3:
            vals = [x.split(b"\0")[0].decode("utf-8", "replace") for x in tab]
            return nom, vals[0] if n == 1 else vals
        tab = tab.astype(tab.dtype.newbyteorder("="))
        return nom, (tab[0].item() if not forme else tab.reshape(forme))

    # -- variable
    @property
    def forme(self) -> tuple[int, ...]:
        e = self._messages(0x01)
        if not e:
            raise ErreurHdf5(f"{self.nom} n'est pas une variable")
        return _espace(e[0], self.f.sl)

    @property
    def type(self) -> TypeHdf5:
        return _type(self._messages(0x03)[0])[0]

    def lire(self) -> np.ndarray:
        """Contenu de la variable (types numériques)."""
        f = self.f
        forme = self.forme
        typ = self.type
        if typ.dtype is None or typ.classe not in (0, 1):
            raise ErreurHdf5(f"{self.nom} : type non numérique")
        dtype = typ.dtype
        filtres = self._filtres()
        remplissage = self._remplissage(dtype)
        couche = self._messages(0x08)[0]
        version = couche[0]
        if version not in (3, 4):
            raise ErreurHdf5(f"{self.nom} : disposition version {version} non lue")
        classe = couche[1]
        n = int(np.prod(forme)) if forme else 1
        if classe == 0:  # compact
            taille = _ent(couche, 2, 2)
            return self._natif(np.frombuffer(couche[4:4 + taille], dtype=dtype, count=n).reshape(forme))
        if classe == 1:  # contigu
            adr = _ent(couche, 2, f.so)
            if adr == _INDEFINI:
                return np.full(forme, remplissage, dtype=dtype.newbyteorder("="))
            return self._natif(np.frombuffer(f._octets(adr, n * dtype.itemsize), dtype=dtype).reshape(forme))
        if classe != 2:
            raise ErreurHdf5(f"{self.nom} : disposition {classe} non lue")
        sortie = np.full(forme, remplissage, dtype=dtype.newbyteorder("="))
        for origine, morceau, brut, masque in self._morceaux(couche, forme, filtres is not None):
            donnees = self._defiltrer(brut, filtres, masque, dtype.itemsize)
            tab = np.frombuffer(donnees, dtype=dtype, count=int(np.prod(morceau))).reshape(morceau)
            sel_out = tuple(slice(o, min(o + c, d)) for o, c, d in zip(origine, morceau, forme))
            sel_in = tuple(slice(0, s.stop - s.start) for s in sel_out)
            sortie[sel_out] = tab[sel_in]
        return sortie

    @staticmethod
    def _natif(tab: np.ndarray) -> np.ndarray:
        return tab.astype(tab.dtype.newbyteorder("="))

    def _remplissage(self, dtype: np.dtype):
        for d in self._messages(0x05):
            version = d[0]
            if version in (1, 2):
                if d[3] and len(d) >= 8:
                    taille = _ent(d, 4, 4)
                    if taille == dtype.itemsize:
                        return np.frombuffer(d[8:8 + taille], dtype=dtype)[0]
            elif version == 3:
                if d[1] & 0x20:
                    taille = _ent(d, 2, 4)
                    if taille == dtype.itemsize:
                        return np.frombuffer(d[6:6 + taille], dtype=dtype)[0]
        return 0

    def _filtres(self) -> list[tuple[int, list[int]]] | None:
        e = self._messages(0x0B)
        if not e:
            return None
        d = e[0]
        version = d[0]
        nb = d[1]
        p = 8 if version == 1 else 2
        res = []
        for _ in range(nb):
            ident = _ent(d, p, 2)
            if version == 1 or ident >= 256:
                n_nom = _ent(d, p + 2, 2)
                p += 4
            else:
                n_nom = 0
                p += 2
            p += 2  # drapeaux
            n_val = _ent(d, p, 2)
            p += 2
            if version == 1:
                p += ((n_nom + 7) // 8) * 8
            else:
                p += n_nom
            vals = [_ent(d, p + 4 * i, 4) for i in range(n_val)]
            p += 4 * n_val
            if version == 1 and n_val % 2:
                p += 4
            res.append((ident, vals))
        return res

    @staticmethod
    def _defiltrer(brut: bytes, filtres, masque: int, taille_elem: int) -> bytes:
        if not filtres:
            return brut
        donnees = bytes(brut)
        for i in range(len(filtres) - 1, -1, -1):
            if masque & (1 << i):
                continue
            ident, vals = filtres[i]
            if ident == 1:
                donnees = zlib.decompress(donnees)
            elif ident == 2:
                n = vals[0] if vals else taille_elem
                tab = np.frombuffer(donnees, dtype=np.uint8)
                k = tab.size // n
                corps = tab[:k * n].reshape(n, k).T.reshape(-1)
                donnees = corps.tobytes() + tab[k * n:].tobytes()
            elif ident == 3:
                donnees = donnees[:-4]
            else:
                raise ErreurHdf5(f"filtre HDF5 {ident} non lu")
        return donnees

    def _morceaux(self, couche: bytes, forme: tuple[int, ...], filtre: bool):
        """Itère (origine, forme du morceau, octets bruts, masque de filtres)."""
        f = self.f
        version = couche[0]
        rang = len(forme)
        if version == 3:
            ndim = couche[2]
            arbre = _ent(couche, 3, f.so)
            morceau = tuple(_ent(couche, 3 + f.so + 4 * i, 4) for i in range(ndim))[:rang]
            if arbre == _INDEFINI:
                return
            yield from self._arbre_b1(arbre, ndim, morceau)
            return
        drapeaux = couche[2]
        ndim = couche[3]
        n_enc = couche[4]
        p = 5
        dims = [_ent(couche, p + i * n_enc, n_enc) for i in range(ndim)]
        p += ndim * n_enc
        morceau = tuple(dims[:rang])
        index = couche[p]
        p += 1
        grille = [math.ceil(d / c) if c else 0 for d, c in zip(forme, morceau)]
        taille_brute = int(np.prod(morceau)) * dims[-1]
        if index == 1:  # morceau unique
            if drapeaux & 0x02:
                taille_f = _ent(couche, p, f.sl)
                masque = _ent(couche, p + f.sl, 4)
                p += f.sl + 4
            else:
                taille_f, masque = taille_brute, 0
            adr = _ent(couche, p, f.so)
            if adr != _INDEFINI:
                yield (0,) * rang, morceau, f._octets(adr, taille_f), masque
            return
        if index == 2:  # implicite
            adr = _ent(couche, p, f.so)
            if adr == _INDEFINI:
                return
            for k, origine in enumerate(_origines(grille, morceau)):
                yield origine, morceau, f._octets(adr + k * taille_brute, taille_brute), 0
            return
        if index == 3:  # tableau fixe
            p += 1
            adr = _ent(couche, p, f.so)
            if adr == _INDEFINI:
                return
            for k, (a, taille_f, masque) in enumerate(self._tableau_fixe(adr, filtre)):
                if a == _INDEFINI:
                    continue
                origine = _origine(k, grille, morceau)
                yield origine, morceau, f._octets(a, taille_f if filtre else taille_brute), masque
            return
        raise ErreurHdf5(f"{self.nom} : index de morceaux {index} non lu")

    def _tableau_fixe(self, adr: int, filtre: bool) -> list[tuple[int, int, int]]:
        f = self.f
        m = f._m
        f._signature(adr, b"FAHD")
        client = m[adr + 5]
        taille_elem = m[adr + 6]
        bits_page = m[adr + 7]
        n = f._lng(adr + 8)
        bloc = f._off(adr + 8 + f.sl)
        f._signature(bloc, b"FADB")
        q = bloc + 6 + f.so
        par_page = 1 << bits_page
        pagine = n > par_page
        if pagine:
            n_pages = math.ceil(n / par_page)
            q += (n_pages + 7) // 8 + 4  # carte des pages et somme de contrôle de l'en-tête du bloc
        res = []
        for i in range(n):
            if pagine and i > 0 and i % par_page == 0:
                q += 4  # somme de contrôle de la page précédente
            a = f._off(q)
            if client == 1:
                n_taille = taille_elem - f.so - 4
                taille_f = _ent(m, q + f.so, n_taille)
                masque = _ent(m, q + f.so + n_taille, 4)
            else:
                taille_f, masque = 0, 0
            res.append((a, taille_f, masque))
            q += taille_elem
        return res

    def _arbre_b1(self, adr: int, ndim: int, morceau: tuple[int, ...]):
        f = self.f
        m = f._m
        f._signature(adr, b"TREE")
        if m[adr + 4] != 1:
            raise ErreurHdf5("arbre B v1 : nœud de morceaux attendu")
        niveau = m[adr + 5]
        n = _ent(m, adr + 6, 2)
        q = adr + 8 + 2 * f.so
        taille_cle = 8 + 8 * ndim
        for _ in range(n):
            taille = _ent(m, q, 4)
            masque = _ent(m, q + 4, 4)
            origine = tuple(_ent(m, q + 8 + 8 * i, 8) for i in range(ndim - 1))
            enfant = f._off(q + taille_cle)
            if niveau == 0:
                yield origine, morceau, f._octets(enfant, taille), masque
            else:
                yield from self._arbre_b1(enfant, ndim, morceau)
            q += taille_cle + f.so


def _origine(k: int, grille: list[int], morceau: tuple[int, ...]) -> tuple[int, ...]:
    res = []
    for g, c in zip(reversed(grille), reversed(morceau)):
        res.append((k % g) * c)
        k //= g
    return tuple(reversed(res))


def _origines(grille: list[int], morceau: tuple[int, ...]):
    for k in range(int(np.prod(grille))):
        yield _origine(k, grille, morceau)


# ---------------------------------------------------------------------------------------------------------------------
# Atlas de courants 2D du SHOM (netCDF-4)
# ---------------------------------------------------------------------------------------------------------------------

@dataclass
class AtlasCourants:
    """Atlas horaire de courants de surface sur une grille géographique régulière.

    u, v : (états, échéances, lignes, colonnes), m/s, vers l'Est et vers le Nord ; NaN hors données. etats :
    coefficients (45, 95) ; heures : échéances relatives à la PM du port de référence (h) ; lat, lon : centres des
    lignes et colonnes (degrés, croissants)."""
    nom: str
    lat: np.ndarray
    lon: np.ndarray
    heures: np.ndarray
    etats: np.ndarray
    u: np.ndarray
    v: np.ndarray
    port_reference: str
    attributs: dict = field(default_factory=dict)


def decrire_netcdf(chemin: Path) -> dict:
    """Variables (forme, attributs) et attributs globaux d'un fichier netCDF-4 : aide à l'inspection."""
    with FichierHdf5(chemin) as f:
        res = {"attributs": f.racine.attributs(), "variables": {}}
        for nom in f.racine.liens():
            o = f.racine[nom]
            try:
                forme = o.forme
            except (ErreurHdf5, IndexError):
                forme = None
            res["variables"][nom] = {"forme": forme, "attributs": o.attributs()}
        return res


def lire_variable_netcdf(chemin: Path, nom: str) -> tuple[np.ndarray, dict]:
    """Valeurs d'une variable netCDF-4 (_FillValue → NaN pour les flottants ; scale_factor et add_offset appliqués)."""
    with FichierHdf5(chemin) as f:
        o = f.racine[nom]
        val = o.lire()
        att = o.attributs()
    remplissage = att.get("_FillValue")
    if remplissage is not None:
        rv = np.asarray(remplissage).reshape(-1)[0]
        masque = val == rv
    else:
        masque = np.zeros(val.shape, dtype=bool)
    if "scale_factor" in att or "add_offset" in att or val.dtype.kind == "f":
        val = val.astype(np.float64)
        val = val * float(np.asarray(att.get("scale_factor", 1.0)).reshape(-1)[0]) \
            + float(np.asarray(att.get("add_offset", 0.0)).reshape(-1)[0])
        val[masque] = np.nan
    return val, att
