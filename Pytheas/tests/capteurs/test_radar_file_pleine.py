# ETDEL © 2026 — tests du radar : file d'entrée trouvée pleine au vidage, aucun lot sur l'instantané périmé
"""`boucle_radar` (docs/20_instruments.md § 6.3) : file pleine, le lot attend l'instantané frais suivant et repart du
gisement courant ; file non pleine, seul le dernier instantané compte, comme avant."""

from __future__ import annotations

import queue
import threading
import time

from pytheas.serveur.capteurs.radar import processus as P


def _boucle(monkeypatch, paquets):
    """Lots calculés (pas, `dernier` à l'entrée) pour des paquets d'instantanés posés chacun d'un coup."""
    lots = []

    def calculer_lot(exercice, reglages, pas, *_):
        lots.append((pas, exercice.dernier))
        exercice.dernier = pas
        return []

    monkeypatch.setattr(P, "preparer_exercice", lambda numero, donnees, *_: P._Exercice(numero, donnees, None, None, {},
                                                                                    marees=[None]))
    monkeypatch.setattr(P, "calculer_lot", calculer_lot)
    entree, controle, resultats = queue.Queue(P.TAILLE_FILE), queue.Queue(), queue.Queue()
    controle.put(("exercice", 1, {}))
    fil = threading.Thread(target=P.boucle_radar, args=(entree, controle, resultats, ("127.0.0.1", 9), P.Reglages()),
                           daemon=True)
    fil.start()
    for paquet in paquets:
        with entree.mutex:                       # posés d'un coup : le vidage les voit tous
            entree.queue.extend((1, pas, pas * 0.02, (), (), None, 0) for pas in paquet)
            entree.unfinished_tasks += len(paquet)
            entree.not_empty.notify()
        fin = time.perf_counter() + 2.0
        while entree.qsize() and time.perf_counter() < fin:
            time.sleep(0.01)
        time.sleep(0.15)
    controle.put(("fin",))
    fil.join(5)
    return lots, resultats.get(timeout=5)


def test_file_pleine_aucun_lot_sur_le_perime(monkeypatch):
    perimes = [5 * k for k in range(1, P.TAILLE_FILE + 1)]
    lots, bilan = _boucle(monkeypatch, [[5], perimes, [1000], [1005]])
    assert lots == [(5, None), (1000, None), (1005, 1000)]      # frais : du gisement courant, sans rattrapage
    assert bilan["sautes"] == P.TAILLE_FILE


def test_file_non_pleine_inchangee(monkeypatch):
    lots, bilan = _boucle(monkeypatch, [[5], [10, 15, 20], list(range(25, 5 * P.TAILLE_FILE + 25, 5))[:-1]])
    assert lots == [(5, None), (20, 5), (5 * P.TAILLE_FILE + 15, 20)]
    assert bilan["sautes"] == 2 + P.TAILLE_FILE - 2
