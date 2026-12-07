Rapport — retrait de `pas_max_manoeuvre` (agent propulsion, 10/11/2026)

1. **Fichiers modifiés**
   - `pytheas/serveur/physique/machine.py` : clé `pas_max_manoeuvre` retirée (champ, lecture, loi du levier) ; en mode manœuvre, levier ±x → pas ±x·P_D_max, l'arrière ×|pas_arriere_levier|. Code identique à HEAD hors commentaires.
   - `pytheas/serveur/physique/__init__.py` : description de l'ordre « pas_<nom> » remise d'accord.
   - `navires/ferry_eflexer/navire.toml` (écrite à la main) : `pas_max_manoeuvre` retirée ; commentaire réécrit selon le § 5.4 ; `pas_arriere_levier = -1.0`, fraction de P_D_max.
   - `navires/ferry_barfleur`, `ferry_pride_of_kent`, `roulier_coraggio`, `ferry_cote_d_opale` : régénérées par `estimer_navire`. Le diff ne retire que la ligne `pas_max_manoeuvre`. `estimer_navire.py` n'avait pas à changer : il recopie `[machine.dynamique]` de l'E-Flexer.
   - `tests/propulsion/test_helices_pas_variable.py` : le test « levier 100 % = 0,65 P_D_max » devient « levier = pas » (consigne ±x·P_D_max). Le test « ≈ 1 250 kN au point fixe » n'a plus de source au § 5.4 : il vérifie maintenant que le limiteur de charge borne le pas. Aucun test de `tests/navires` ne citait la clé.
2. **Empreinte** : un exercice E-Flexer de 360 s en mode manœuvre (levier +1, −1, ±0,5 en crabe, 0,3 avec barre) a tourné sur l'arbre de HEAD (`git archive` en dossier temporaire), puis sur le code courant. Valeurs affichées identiques, empreinte différente (69b759b4… contre 30081cea…). J'ai remplacé les fichiers un à un dans l'arbre de HEAD : fiche E-Flexer, `machine.py`, `helices.py`, `wageningen_b.py` et `safrans.py` courants redonnent l'empreinte de HEAD au bit près. L'écart vient seulement de `coque_mmg.py` : le nouveau calcul de I0 par Gauss-Legendre (travail hydro, gardé) modifie le résultat au niveau de l'arrondi.
3. **Tests** : `pytest tests/propulsion tests/navires tests/noyau -q -m "not lent"` → 1 317 réussis, 3 échecs attendus, 0 échec.
4. **Banc E-Flexer** (`--complet --navire ferry_eflexer`, 9 min 36 s) : 107 mesures, 81 conformes, 1 écart consigné, 2 NON CONFORMES, 23 relevés.
   - Point fixe : levier +100 % → consigne 1,0, pas réel borné à 0,656 par la régulation de charge, 1 246 kN par ligne (crabe ±100 % : +1 247 / −1 242 kN).
   - Arrière toute établi : −21,53 nœuds (de nouveau la valeur d'avant ; −15,6 avec 0,65).
   - Arrêt : 3,14 L.
   - Crabe ±20 % : 12,6 °/min.
   - E4-10 « régime minimal » 89,3 % : de nouveau écart consigné.
   - Les 2 NON CONFORMES sont dans E4-10 à 24 nœuds : régime maximal 179,9 % (survitesse déjà décrite dans `journal/eflexer_pas_regime.md`), et butée avant → butée arrière non atteinte en 60 s (pas final −0,437). Mes changements n'y agissent pas : ils ne changent que le mode manœuvre, et cette physique est celle de HEAD. Ce sont les lignes ajoutées au banc dans E4-10. Les cinq non-conformités dues à 0,65 (départ à la butée, vitesse du pas, pas nul, décharge, butée arrière au point fixe) ont disparu.
5. **Hors de mon périmètre**
   - Agent validation : `banc_essais/fiches.py` `pas_arriere()` est de nouveau juste, rien à faire.
   - Agent validation : les 2 non-conformités d'E4-10 à 24 nœuds restent à traiter (critère ou physique, à décider).
   - Agent principal et interface : le point 9 (b) du journal de conformité (connaître `pas_max_manoeuvre` côté conning) n'a plus d'objet.
6. **Doute** : le test « ≈ 1 250 kN » est devenu qualitatif, faute de chiffre sourcé. Si ETDEL confirme sa mesure de poussée, il faudra l'écrire au § 5.4 pour lui redonner une valeur. Rien de commité.

Références — utilisés : `docs/10_physique.md` § 5.4 ; `.claude/taches/brief_corrections.md` ; `.claude/taches/journal/propulsion_conformite.md`. Utiles : `docs/recherches/eflexer_pas_symetrique.md`, `journal/eflexer_pas_regime.md`.
