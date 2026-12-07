# monde_recette : bâti collé sous un modèle posé
- `recette.py`, `bati_monde` : un bâtiment construit (toits ≥ moitié de son emprise) dont plus de la moitié de l'emprise est sous un modèle posé est un écart, quel que soit son maître ; avant, le motif « portés par le modèle » ne servait qu'aux non construits.
- `emprises_remarquables` (dict identifiant → emprise) couvre maintenant tout modèle posé : objet de maître, ajout de fiche, décor lointain, amer ; hors bâti collé, sol du décor (`decor`) et mobilier des quais. Emprise = triangles vus de dessus réunis, tournés du cap (empreinte réelle, pas une boîte).
- Seuil : la moitié de l'emprise du bâtiment, celui de l'emprise du toit qui le dit construit (§ 7.8.4) ; le recouvrement partiel d'un bord (mur mitoyen, débord de toit) reste admis.
- `preuve.py` : défaut « modèle d'un autre maître reposé sur un bâtiment construit » (le plus emprisé, hors `pose`, posé sur le centre d'un bâtiment d'un autre maître, non écarté, couvert) ; `preuve --monde` : 14 défauts sur 14.
- `recette --monde` sur build/monde/ (non régénéré) : CONFORME, 0 écart : le build du 18/11 19:28 n'a plus de toit sous LHV-BUISGL-8591 (les quatre PDM-BUISGL y sont déjà écartés), donc le cas d'ETDEL n'y est plus reproductible ; aucun autre bâtiment concerné.
- Avec l'ancien maître de port_2000 (HEAD) contre ce build : rien non plus, pour la même raison ; les quatre ont 99-100 % d'emprise sous le modèle, donc seraient relevés dès qu'ils sont construits.
- Non relancé : le monde ; aucun commit.
