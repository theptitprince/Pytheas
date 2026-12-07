# ETDEL © 2026 — triangulation de polygones à trous par découpe d'oreilles (aplats de la carte et du décor)
"""Triangulation d'un polygone (contour extérieur et trous) en triangles, pour les aplats des cartes et les dessus des
terres du décor 3D : Python calcule une fois, Godot dessine les triangles.

Algorithme de découpe d'oreilles (« ear clipping ») tel que le décrit la bibliothèque earcut de Mapbox (licence ISC,
https://github.com/mapbox/earcut), récrit ici en Python :
1. chaque anneau devient une liste circulaire doublement chaînée de sommets, le contour extérieur dans un sens et les
   trous dans l'autre ;
2. chaque trou est rattaché au contour par un « pont » (Eberly, *Triangulation by ear clipping*, 2008) : du sommet le
   plus à gauche du trou vers le sommet visible du contour le plus proche sur sa gauche ; le polygone devient simple
   (anneau unique qui passe deux fois par chaque pont) ;
3. découpe des oreilles : un sommet convexe dont le triangle (précédent, sommet, suivant) ne contient aucun autre
   sommet concave est retiré et donne un triangle ; au-delà de 80 sommets, les sommets candidats sont cherchés par un
   index en courbe de Morton (ordre z) au lieu d'un parcours complet ;
4. en cas d'impasse (polygone dégénéré), trois passes de secours : points confondus et colinéaires retirés,
   auto-intersections locales réparées, puis découpe du polygone en deux par une diagonale valide.
Le résultat couvre le polygone sans recouvrement quand il est simple ; sur un polygone qui se recoupe, il reste
raisonnable (aplats d'affichage seulement, jamais de calcul physique).
"""

from __future__ import annotations

import math


class _Noeud:
    __slots__ = ("i", "x", "y", "prev", "next", "z", "prevZ", "nextZ", "steiner")

    def __init__(self, i: int, x: float, y: float) -> None:
        self.i = i
        self.x = x
        self.y = y
        self.prev: _Noeud | None = None
        self.next: _Noeud | None = None
        self.z = 0
        self.prevZ: _Noeud | None = None
        self.nextZ: _Noeud | None = None
        self.steiner = False


def trianguler(anneaux: list[list[tuple[float, float]]]) -> tuple[list[tuple[float, float]], list[int]]:
    """Anneaux [(x, y), …] (le premier : contour extérieur, les suivants : trous ; fermés implicitement, sens
    quelconque) → (sommets à plat, indices des triangles par trois dans ces sommets)."""
    sommets: list[tuple[float, float]] = []
    trous: list[int] = []
    for k, anneau in enumerate(anneaux):
        points = list(anneau)
        if len(points) > 1 and points[0] == points[-1]:
            points.pop()
        if k > 0:
            if len(points) < 3:
                continue
            trous.append(len(sommets))
        sommets.extend((float(x), float(y)) for x, y in points)
    if len(anneaux) == 0 or len(sommets) < 3:
        return sommets, []
    return sommets, _earcut(sommets, trous)


def _earcut(points: list[tuple[float, float]], trous: list[int]) -> list[int]:
    fin_exterieur = trous[0] if trous else len(points)
    exterieur = _liste(points, 0, fin_exterieur, True)
    triangles: list[int] = []
    if exterieur is None or exterieur.next is exterieur.prev:
        return triangles
    if trous:
        exterieur = _eliminer_trous(points, trous, exterieur)
    x_min = y_min = 0.0
    inverse = 0.0
    if len(points) > 80:
        xs = [p[0] for p in points[:fin_exterieur]]
        ys = [p[1] for p in points[:fin_exterieur]]
        x_min, y_min = min(xs), min(ys)
        etendue = max(max(xs) - x_min, max(ys) - y_min)
        inverse = 32767.0 / etendue if etendue != 0.0 else 0.0
    _decouper(exterieur, triangles, x_min, y_min, inverse, 0)
    return triangles


def _aire_signee(points: list[tuple[float, float]], debut: int, fin: int) -> float:
    somme = 0.0
    j = fin - 1
    for i in range(debut, fin):
        somme += (points[j][0] - points[i][0]) * (points[i][1] + points[j][1])
        j = i
    return somme


def _liste(points: list[tuple[float, float]], debut: int, fin: int, horaire: bool) -> _Noeud | None:
    dernier = None
    if horaire == (_aire_signee(points, debut, fin) > 0.0):
        for i in range(debut, fin):
            dernier = _inserer(i, points[i][0], points[i][1], dernier)
    else:
        for i in range(fin - 1, debut - 1, -1):
            dernier = _inserer(i, points[i][0], points[i][1], dernier)
    if dernier is not None and _egaux(dernier, dernier.next):
        _retirer(dernier)
        dernier = dernier.next
    return dernier


def _filtrer(debut: _Noeud | None, fin: _Noeud | None = None) -> _Noeud | None:
    if debut is None:
        return debut
    if fin is None:
        fin = debut
    p = debut
    while True:
        encore = False
        if not p.steiner and (_egaux(p, p.next) or _aire(p.prev, p, p.next) == 0.0):
            _retirer(p)
            p = fin = p.prev
            if p is p.next:
                break
            encore = True
        else:
            p = p.next
        if not (encore or p is not fin):
            break
    return fin


def _decouper(oreille: _Noeud | None, triangles: list[int], x_min: float, y_min: float, inverse: float,
              passe: int) -> None:
    if oreille is None:
        return
    if passe == 0 and inverse:
        _indexer(oreille, x_min, y_min, inverse)
    arret = oreille
    while oreille.prev is not oreille.next:
        precedent, suivant = oreille.prev, oreille.next
        if _oreille_index(oreille, x_min, y_min, inverse) if inverse else _est_oreille(oreille):
            triangles.extend((precedent.i, oreille.i, suivant.i))
            _retirer(oreille)
            oreille = suivant.next
            arret = suivant.next
            continue
        oreille = suivant
        if oreille is arret:
            if passe == 0:
                _decouper(_filtrer(oreille), triangles, x_min, y_min, inverse, 1)
            elif passe == 1:
                oreille = _reparer_intersections(_filtrer(oreille), triangles)
                _decouper(oreille, triangles, x_min, y_min, inverse, 2)
            elif passe == 2:
                _scinder(oreille, triangles, x_min, y_min, inverse)
            break


def _est_oreille(oreille: _Noeud) -> bool:
    a, b, c = oreille.prev, oreille, oreille.next
    if _aire(a, b, c) >= 0.0:
        return False
    x0, x1 = min(a.x, b.x, c.x), max(a.x, b.x, c.x)
    y0, y1 = min(a.y, b.y, c.y), max(a.y, b.y, c.y)
    p = c.next
    while p is not a:
        if (x0 <= p.x <= x1 and y0 <= p.y <= y1 and _dans_triangle(a.x, a.y, b.x, b.y, c.x, c.y, p.x, p.y)
                and _aire(p.prev, p, p.next) >= 0.0):
            return False
        p = p.next
    return True


def _oreille_index(oreille: _Noeud, x_min: float, y_min: float, inverse: float) -> bool:
    a, b, c = oreille.prev, oreille, oreille.next
    if _aire(a, b, c) >= 0.0:
        return False
    x0, x1 = min(a.x, b.x, c.x), max(a.x, b.x, c.x)
    y0, y1 = min(a.y, b.y, c.y), max(a.y, b.y, c.y)
    z_min = _ordre_z(x0, y0, x_min, y_min, inverse)
    z_max = _ordre_z(x1, y1, x_min, y_min, inverse)

    def bloque(p: _Noeud) -> bool:
        return (x0 <= p.x <= x1 and y0 <= p.y <= y1 and p is not a and p is not c
                and _dans_triangle(a.x, a.y, b.x, b.y, c.x, c.y, p.x, p.y) and _aire(p.prev, p, p.next) >= 0.0)

    p, n = oreille.prevZ, oreille.nextZ
    while p is not None and p.z >= z_min and n is not None and n.z <= z_max:
        if bloque(p):
            return False
        p = p.prevZ
        if bloque(n):
            return False
        n = n.nextZ
    while p is not None and p.z >= z_min:
        if bloque(p):
            return False
        p = p.prevZ
    while n is not None and n.z <= z_max:
        if bloque(n):
            return False
        n = n.nextZ
    return True


def _reparer_intersections(debut: _Noeud | None, triangles: list[int]) -> _Noeud | None:
    if debut is None:
        return None
    p = debut
    while True:
        a, b = p.prev, p.next.next
        if (not _egaux(a, b) and _se_coupent(a, p, p.next, b) and _localement_dedans(a, b)
                and _localement_dedans(b, a)):
            triangles.extend((a.i, p.i, b.i))
            _retirer(p)
            _retirer(p.next)
            p = debut = b
        p = p.next
        if p is debut:
            break
    return _filtrer(p)


def _scinder(debut: _Noeud, triangles: list[int], x_min: float, y_min: float, inverse: float) -> None:
    a = debut
    while True:
        b = a.next.next
        while b is not a.prev:
            if a.i != b.i and _diagonale_valide(a, b):
                c = _couper(a, b)
                a = _filtrer(a, a.next)
                c = _filtrer(c, c.next)
                _decouper(a, triangles, x_min, y_min, inverse, 0)
                _decouper(c, triangles, x_min, y_min, inverse, 0)
                return
            b = b.next
        a = a.next
        if a is debut:
            break


def _eliminer_trous(points: list[tuple[float, float]], trous: list[int], exterieur: _Noeud) -> _Noeud:
    file = []
    for k, debut in enumerate(trous):
        fin = trous[k + 1] if k + 1 < len(trous) else len(points)
        liste = _liste(points, debut, fin, False)
        if liste is None:
            continue
        if liste is liste.next:
            liste.steiner = True
        file.append(_plus_a_gauche(liste))
    file.sort(key=lambda n: (n.x, n.y))
    for trou in file:
        exterieur = _eliminer_trou(trou, exterieur)
    return exterieur


def _eliminer_trou(trou: _Noeud, exterieur: _Noeud) -> _Noeud:
    pont = _pont(trou, exterieur)
    if pont is None:
        return exterieur
    retour = _couper(pont, trou)
    _filtrer(retour, retour.next)
    return _filtrer(pont, pont.next)


def _pont(trou: _Noeud, exterieur: _Noeud) -> _Noeud | None:
    p = exterieur
    hx, hy = trou.x, trou.y
    qx = -math.inf
    m = None
    while True:
        if p.next.y <= hy <= p.y and p.next.y != p.y:
            x = p.x + (hy - p.y) * (p.next.x - p.x) / (p.next.y - p.y)
            if qx < x <= hx:
                qx = x
                m = p if p.x < p.next.x else p.next
                if x == hx:
                    return m
        p = p.next
        if p is exterieur:
            break
    if m is None:
        return None
    arret = m
    mx, my = m.x, m.y
    tangente_min = math.inf
    p = m
    while True:
        if hx >= p.x >= mx and hx != p.x and _dans_triangle(hx if hy < my else qx, hy, mx, my,
                                                              qx if hy < my else hx, hy, p.x, p.y):
            tangente = abs(hy - p.y) / (hx - p.x)
            if _localement_dedans(p, trou) and (tangente < tangente_min or (
                    tangente == tangente_min and (p.x > m.x or (p.x == m.x and _secteur_contient(m, p))))):
                m = p
                tangente_min = tangente
        p = p.next
        if p is arret:
            break
    return m


def _secteur_contient(m: _Noeud, p: _Noeud) -> bool:
    return _aire(m.prev, m, p.prev) < 0.0 and _aire(p.next, m, m.next) < 0.0


def _indexer(debut: _Noeud, x_min: float, y_min: float, inverse: float) -> None:
    p = debut
    while True:
        if p.z == 0:
            p.z = _ordre_z(p.x, p.y, x_min, y_min, inverse)
        p.prevZ = p.prev
        p.nextZ = p.next
        p = p.next
        if p is debut:
            break
    p.prevZ.nextZ = None
    p.prevZ = None
    _trier(p)


def _trier(liste: _Noeud) -> _Noeud:
    """Tri par fusion de la liste chaînée par nextZ, selon z (Simon Tatham)."""
    taille = 1
    while True:
        p = liste
        liste = None
        queue = None
        fusions = 0
        while p is not None:
            fusions += 1
            q = p
            taille_p = 0
            for _ in range(taille):
                taille_p += 1
                q = q.nextZ
                if q is None:
                    break
            taille_q = taille
            while taille_p > 0 or (taille_q > 0 and q is not None):
                if taille_p != 0 and (taille_q == 0 or q is None or p.z <= q.z):
                    e = p
                    p = p.nextZ
                    taille_p -= 1
                else:
                    e = q
                    q = q.nextZ
                    taille_q -= 1
                if queue is not None:
                    queue.nextZ = e
                else:
                    liste = e
                e.prevZ = queue
                queue = e
            p = q
        queue.nextZ = None
        taille *= 2
        if fusions <= 1:
            return liste


def _ordre_z(x: float, y: float, x_min: float, y_min: float, inverse: float) -> int:
    xi = int((x - x_min) * inverse) & 0xFFFF
    yi = int((y - y_min) * inverse) & 0xFFFF
    xi = (xi | (xi << 8)) & 0x00FF00FF
    xi = (xi | (xi << 4)) & 0x0F0F0F0F
    xi = (xi | (xi << 2)) & 0x33333333
    xi = (xi | (xi << 1)) & 0x55555555
    yi = (yi | (yi << 8)) & 0x00FF00FF
    yi = (yi | (yi << 4)) & 0x0F0F0F0F
    yi = (yi | (yi << 2)) & 0x33333333
    yi = (yi | (yi << 1)) & 0x55555555
    return xi | (yi << 1)


def _plus_a_gauche(debut: _Noeud) -> _Noeud:
    p = debut
    gauche = debut
    while True:
        if p.x < gauche.x or (p.x == gauche.x and p.y < gauche.y):
            gauche = p
        p = p.next
        if p is debut:
            return gauche


def _dans_triangle(ax: float, ay: float, bx: float, by: float, cx: float, cy: float, px: float, py: float) -> bool:
    return ((cx - px) * (ay - py) >= (ax - px) * (cy - py)
            and (ax - px) * (by - py) >= (bx - px) * (ay - py)
            and (bx - px) * (cy - py) >= (cx - px) * (by - py))


def _diagonale_valide(a: _Noeud, b: _Noeud) -> bool:
    return (a.next.i != b.i and a.prev.i != b.i and not _coupe_polygone(a, b)
            and ((_localement_dedans(a, b) and _localement_dedans(b, a) and _milieu_dedans(a, b)
                  and (_aire(a.prev, a, b.prev) != 0.0 or _aire(a, b.prev, b) != 0.0))
                 or (_egaux(a, b) and _aire(a.prev, a, a.next) > 0.0 and _aire(b.prev, b, b.next) > 0.0)))


def _aire(p: _Noeud, q: _Noeud, r: _Noeud) -> float:
    return (q.y - p.y) * (r.x - q.x) - (q.x - p.x) * (r.y - q.y)


def _egaux(a: _Noeud, b: _Noeud) -> bool:
    return a.x == b.x and a.y == b.y


def _signe(v: float) -> int:
    return (v > 0.0) - (v < 0.0)


def _sur_segment(p: _Noeud, q: _Noeud, r: _Noeud) -> bool:
    return min(p.x, r.x) <= q.x <= max(p.x, r.x) and min(p.y, r.y) <= q.y <= max(p.y, r.y)


def _se_coupent(p1: _Noeud, q1: _Noeud, p2: _Noeud, q2: _Noeud) -> bool:
    o1, o2 = _signe(_aire(p1, q1, p2)), _signe(_aire(p1, q1, q2))
    o3, o4 = _signe(_aire(p2, q2, p1)), _signe(_aire(p2, q2, q1))
    if o1 != o2 and o3 != o4:
        return True
    return ((o1 == 0 and _sur_segment(p1, p2, q1)) or (o2 == 0 and _sur_segment(p1, q2, q1))
            or (o3 == 0 and _sur_segment(p2, p1, q2)) or (o4 == 0 and _sur_segment(p2, q1, q2)))


def _coupe_polygone(a: _Noeud, b: _Noeud) -> bool:
    p = a
    while True:
        if (p.i != a.i and p.next.i != a.i and p.i != b.i and p.next.i != b.i
                and _se_coupent(p, p.next, a, b)):
            return True
        p = p.next
        if p is a:
            return False


def _localement_dedans(a: _Noeud, b: _Noeud) -> bool:
    if _aire(a.prev, a, a.next) < 0.0:
        return _aire(a, b, a.next) >= 0.0 and _aire(a, a.prev, b) >= 0.0
    return _aire(a, b, a.prev) < 0.0 or _aire(a, a.next, b) < 0.0


def _milieu_dedans(a: _Noeud, b: _Noeud) -> bool:
    p = a
    dedans = False
    px, py = (a.x + b.x) / 2.0, (a.y + b.y) / 2.0
    while True:
        if ((p.y > py) != (p.next.y > py)) and p.next.y != p.y and \
                px < (p.next.x - p.x) * (py - p.y) / (p.next.y - p.y) + p.x:
            dedans = not dedans
        p = p.next
        if p is a:
            return dedans


def _couper(a: _Noeud, b: _Noeud) -> _Noeud:
    a2 = _Noeud(a.i, a.x, a.y)
    b2 = _Noeud(b.i, b.x, b.y)
    an, bp = a.next, b.prev
    a.next = b
    b.prev = a
    a2.next = an
    an.prev = a2
    b2.next = a2
    a2.prev = b2
    bp.next = b2
    b2.prev = bp
    return b2


def _inserer(i: int, x: float, y: float, dernier: _Noeud | None) -> _Noeud:
    p = _Noeud(i, x, y)
    if dernier is None:
        p.prev = p
        p.next = p
    else:
        p.next = dernier.next
        p.prev = dernier
        dernier.next.prev = p
        dernier.next = p
    return p


def _retirer(p: _Noeud) -> None:
    p.next.prev = p.prev
    p.prev.next = p.next
    if p.prevZ is not None:
        p.prevZ.nextZ = p.nextZ
    if p.nextZ is not None:
        p.nextZ.prevZ = p.prevZ


def aire_triangles(sommets: list[tuple[float, float]], triangles: list[int]) -> float:
    """Somme des aires (positives) des triangles : contrôle de couverture."""
    total = 0.0
    for k in range(0, len(triangles), 3):
        (ax, ay), (bx, by), (cx, cy) = (sommets[triangles[k]], sommets[triangles[k + 1]], sommets[triangles[k + 2]])
        total += abs((bx - ax) * (cy - ay) - (cx - ax) * (by - ay)) / 2.0
    return total
