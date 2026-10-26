# ETDEL © 2026 — module machine : régime de chaque ligne d'arbres (J1 : régime constant imposé par l'ordre)
"""Machine propulsive (§ 5.4).

J1 (`type = "regime_constant"`, section [machine] de navire.toml) : le régime de chaque hélice est celui de
l'ordre « regime » (tr/s), tenu constant, sans dynamique ni limitation de charge. C'est la condition des
simulations de Yasukawa & Yoshimura (2015), § 5.1 : « propeller revolution is assumed to be kept the
revolution at U0 constant ».

Publie ctx["n_P"] : liste des régimes (tr/s), indexée comme [[helices]] de navire.toml.

Temps de réponse, limitation de charge et inversion de marche du diesel lent (§ 5.4) viendront avec J4 ;
le régime deviendra alors une variable continue de `actionneurs`.
"""

from __future__ import annotations

from pytheas.commun.types import EFFORTS_NULS, Commandes, Contexte, Efforts, EnvironnementLocal, EtatNavire, ModuleBase

TYPES_PRIS_EN_CHARGE = ("regime_constant",)


class MachineRegimeConstant(ModuleBase):
    """Régime imposé par l'ordre « regime », identique pour toutes les lignes d'arbres (contrat du registre)."""

    nom = "machine"
    variables: tuple[str, ...] = ()
    a_des_discrets = False

    def __init__(self, nombre_helices: int) -> None:
        if nombre_helices < 1:
            raise ValueError("[machine] sans [[helices]] : aucune ligne d'arbres à entraîner")
        self.nombre_helices = nombre_helices

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        n_P = float(cmd.valeur("regime"))
        ctx["n_P"] = [n_P] * self.nombre_helices
        return EFFORTS_NULS


def creer(donnees: dict) -> MachineRegimeConstant | None:
    """Module machine du navire, ou None si navire.toml n'a pas de section [machine]."""
    machine = donnees.get("machine")
    if machine is None:
        return None
    type_machine = machine.get("type")
    if type_machine not in TYPES_PRIS_EN_CHARGE:
        raise ValueError(f"[machine] type « {type_machine} » non pris en charge (attendu : {TYPES_PRIS_EN_CHARGE})")
    return MachineRegimeConstant(len(donnees.get("helices", [])))
