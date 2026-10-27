# ETDEL © 2026 — module machine : régime de chaque ligne d'arbres (J1 : régime constant imposé par l'ordre)
"""Machine propulsive (§ 5.4).

J1 (`type = "regime_constant"`, section [machine] de navire.toml) : le régime de chaque hélice est celui de
l'ordre (tr/s), tenu constant, sans dynamique ni limitation de charge. C'est la condition des simulations de
Yasukawa & Yoshimura (2015), § 5.1 : « propeller revolution is assumed to be kept the revolution at U0
constant », et d'Okuda et al. (2021, Conf. Proc. JASNAOE 32:479–484, § 4.3 : essais libres à régime constant).

Ordres (contrat du registre, 0.5.0) :
- navire sans hélice nommée (KVLCC2) : l'ordre « regime », le même pour toutes les lignes d'arbres (0.4.0) ;
- navire à hélices nommées ([[helices]] nom, ferry bi-hélice) : ctx["n_P"][i] = ordre « regime_<nom i> ».
  Le serveur développe « regime » en un « regime_<nom> » par hélice dès la réception ; un « regime_<nom> » absent
  des ordres prend la valeur de l'ordre « regime » s'il y en a un (ordres donnés directement au modèle, sans le
  serveur : essais, banc), sinon 0.

Publie ctx["n_P"] : liste des régimes (tr/s), indexée comme [[helices]] de navire.toml.

Temps de réponse, limitation de charge et inversion de marche du diesel lent (§ 5.4) viendront avec J4 ;
le régime deviendra alors une variable continue de `actionneurs`.
"""

from __future__ import annotations

from pytheas.commun.types import EFFORTS_NULS, Commandes, Contexte, Efforts, EnvironnementLocal, EtatNavire, ModuleBase

TYPES_PRIS_EN_CHARGE = ("regime_constant",)
COMMANDE_REGIME = "regime"
PREFIXE_REGIME = "regime_"


class MachineRegimeConstant(ModuleBase):
    """Régime imposé par l'ordre « regime » (toutes les lignes) ou « regime_<nom> » (une ligne nommée)."""

    nom = "machine"
    variables: tuple[str, ...] = ()
    a_des_discrets = False

    def __init__(self, nombre_helices: int, noms_helices: tuple[str, ...] = ()) -> None:
        if nombre_helices < 1:
            raise ValueError("[machine] sans [[helices]] : aucune ligne d'arbres à entraîner")
        if noms_helices and len(noms_helices) != nombre_helices:
            raise ValueError(f"[machine] : {len(noms_helices)} noms pour {nombre_helices} hélices")
        self.nombre_helices = nombre_helices
        self.noms_helices = tuple(noms_helices)
        self.commandes = tuple(PREFIXE_REGIME + nom for nom in self.noms_helices)

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        if not self.commandes:
            n_P = float(cmd.valeur(COMMANDE_REGIME))
            ctx["n_P"] = [n_P] * self.nombre_helices
            return EFFORTS_NULS
        commun = cmd.valeur(COMMANDE_REGIME)
        ctx["n_P"] = [float(cmd.valeur(commande, commun)) for commande in self.commandes]
        return EFFORTS_NULS


def creer(donnees: dict) -> MachineRegimeConstant | None:
    """Module machine du navire, ou None si navire.toml n'a pas de section [machine]."""
    machine = donnees.get("machine")
    if machine is None:
        return None
    type_machine = machine.get("type")
    if type_machine not in TYPES_PRIS_EN_CHARGE:
        raise ValueError(f"[machine] type « {type_machine} » non pris en charge (attendu : {TYPES_PRIS_EN_CHARGE})")
    helices = donnees.get("helices", [])
    noms = tuple(h["nom"] for h in helices if "nom" in h)
    if noms and len(noms) != len(helices):
        raise ValueError("[[helices]] : toutes les hélices sont nommées, ou aucune")
    return MachineRegimeConstant(len(helices), noms)
