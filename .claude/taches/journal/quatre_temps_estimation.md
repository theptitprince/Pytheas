# quatre_temps_estimation — fiches estimées régénérées (copie `chantiers\quatre_temps_mak`, rien de commité)
- Cause : les valeurs MaK étaient déjà émises par l'outil (copiées de `ferry_eflexer` [machine.dynamique]) ; seuls quatre commentaires en bout de ligne (`duree_decharge_min_s`, `programme_charge_fractions`, `programme_charge_durees_s`, `pente_charge_urgence_s`) avaient été ajoutés à la main. Aucun `n_s` dans ces fiches.
- Outil (`pytheas/outils/estimer_navire.py`, famille_bi, 1 ligne ajoutée) : commentaire de section [machine.dynamique] « Programme de charge du mode combiné, pente d'urgence et décharge : MaK VM 43 C Propulsion 08.2012 § 2.4, LU ; palier 0,5 ESTIME (fiche E-Flexer). » Famille copie (Côte d'Opale) inchangée : son en-tête renvoie déjà à la fiche E-Flexer, où chaque valeur porte sa source.
- Fiches régénérées par `python -m pytheas.outils.estimer_navire ferry_barfleur ferry_cote_d_opale ferry_pride_of_kent roulier_coraggio` : commentaires seuls, aucune valeur changée. [pilote] réglé de nouveau : gains et contre-barres identiques, seule la date du commentaire passe de 2026-11-11 à 2026-11-23.
- tests/navires/test_estimation.py : 40 passés.
- Suite rapide (`-m "not lent"`) : 2432 passés, 77 sautés, 179 désélectionnés, 3 xfail, aucun échec.
- tests/banc/test_empreintes.py (lents compris) : 20 passés ; identiques au bit près, E4-10 et E4-18 non repassés (inutile).

Références : `docs/40_navires.md` § 8.2 ; `CLAUDE.md` règles 9 et 10 ; `navires/ferry_eflexer/navire.toml` [machine.dynamique] ; journaux `quatre_temps_mak.md`, `quatre_temps_validation.md`.
