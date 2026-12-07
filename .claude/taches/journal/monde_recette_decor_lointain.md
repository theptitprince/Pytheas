# monde_recette : décor lointain (poses de [decor_lointain])
- `outils/monde_recette/recette.py` : `portiques` (habillage par zone) reprend aussi `[decor_lointain].poses` ; position, cap (0,005°), modèle, fichier, collision égaux à la fiche comme pour les portiques.
- Pose à `cote` absolue (cas des ponts) : `reference_cote` « absolue » et cote égale à celle de la fiche à 5 cm ; sans `cote` : sol du maître, comme avant.
- `monde_livre` : anneau `toujours` attendu pour les identifiants de `[decor_lointain]` (§ 7.5.3) ; tout autre `portique_*` reste `moyen`, bâti `moyen`, mobilier et décor `proche`, le reste `toujours`.
- `rien_deux_fois` : les identifiants de `[decor_lointain]` sont de l'habillage.
- Préfixe `portique_` : c'est le générateur (`outils/monde_3d/decor.py`, `portiques()`) qui nomme ainsi les poses de `[decor_lointain]` ; non modifié.
- `preuve.py` : défaut ajouté, anneau `toujours` posé sur un bâti collé (hors décor lointain), relevé par « Monde livré ».
- Contrôles (`build/monde/`, sans régénérer) : « Monde livré » et « Rien ne se crée deux fois » passent ; `preuve --monde` : 13 défauts sur 13 détectés.
- Reste en échec à la recette du monde (hors périmètre, port_2000, agent monde_s57) : « Bâti collé ↔ maître », PDM-BUISGL-10477, faîtage 3,90 m sous le terrain MNT 4,35 m.
