<!-- ETDEL © 2026 — journal de fusion_monde, lot bouées : quatre bouées sur un fond à la PM95, agent monde_socle, 09/12/2026 -->
# fusion_monde, bouées : quatre bouées latérales sur un fond juste sous la PM95

## État pour une reprise
- Fait le 09/12/2026 : fiches, deux passes, coutures, critère des bouées ; rien ne tourne ; aucun verrou à moi.
- Reste à l'orchestrateur : `derives`, `exporteur` (cellules XX3POOLE, XX3SOUTH), grilles, monde, recette du monde, sur ces
  MNT. Je n'ai touché ni `derives.py`, ni `build\derives`, `build\enc`, `build\monde`, ni les cellules.

## Décision et mécanisme
- Décision d'ETDEL (09/12/2026) : BPOO-BOYLAT-0022 « 36 », -0030 « 34 », -0045 « SHM » (base_poole), BSOT-BOYLAT-0005
  « SG 8 » (base_southampton) : fond descendu juste sous la PM95.
- Mécanisme : celui que la procédure a déjà, `[[fonds.chenaux]]` de la fiche (`base_fonds.fonds_chenaux`). On peut y donner
  une profondeur négative, ce qui a un précédent : Littlehampton, base_brighton. Il passe avant l'écrêtage à la PM95, ce
  qui laisse un fond plus bas qu'elle. **Aucun changement de `base_fonds.py`**, donc aucun autre MNT touché (pas de contrôle
  des 34 autres MNT nécessaire).
- Écart à l'esprit de la clé, dit dans les fiches : `fonds_chenaux` attend une « profondeur publiée, source citée » ; ici,
  aucune profondeur publiée, la valeur est ESTIME et sa source est la décision d'ETDEL. C'est un chenal d'une maille par
  bouée, nommé par la bouée. Je n'ai inventé aucun mécanisme.

## Où la recette juge et ce qui en découle
- `recette.bouees` (l. 1139–1153) : maille de 25 m du cadre du MNT qui contient la bouée (`maille`, l. 558).
  - Mode monde : fond = cote du monde au centre de cette maille (`altitude_monde`). Lu en lecture seule dans `build\monde`
    (ancien) : le niveau qui répond aux 4 centres est `fonds_25` (25), c'est-à-dire le MNT de base lui-même, sans le
    bilinéaire du 13.
  - eau = ZH(centre) − fond ; cote = ZH(bouée) − eau ; PM95 du lieu à la bouée (`surface`, les fiches de base n'ont pas
    de `[niveaux]`).
  - Exigé : cote < PM95(bouée) ; si eau ≤ 0, la bouée doit aussi être dans une DEPARE à DRVAL1 < 0.
- `base_fonds` écrête à la PM95 au centre de la maille. D'où l'écart de SHM : R = PM95 − ZH vaut 3,30659 m à la bouée
  contre 3,30721 m au centre, soit 0,6 mm (le 0,3 mm de la tâche était fond − PM95 lu autrement).
- Étendue : la seule maille qui contient chaque bouée. L'axe ESTIME va de la bouée (maître) au centre de sa maille, en
  WGS84 à 7 décimales (aller-retour à 5 mm au plus). Largeur ESTIME 1 m : seul ce centre est à moins de 0,5 m de l'axe,
  les centres voisins sont à 25 m. `base_fonds` dit « 1 mailles d'eau, 1 approfondies » pour chaque chenal.
- Profondeur ESTIME = −min(R bouée, R centre) + 0,01 m, arrondie au mm vers le bas (`# ESTIME` en fiche).
  - 0,01 m comme `fonds.MARCHE` : c'est le « juste sous ».
  - Il est au-dessus de l'écart des deux évaluations (0,6 mm) et des arrondis float32 (1e-7 m), et sous la décimale des
    sondes.

| bouée | profondeur (m sous ZH) | fond avant → après (m NM) | PM95 bouée (recette) | marge recette | marge base_fonds (centre) |
|---|---|---|---|---|---|
| 36 (BPOO-BOYLAT-0022) | −1,976 | 0,65491 → 0,64450 | 0,65491 | 1,04 cm | 1,04 cm |
| 34 (BPOO-BOYLAT-0030) | −1,976 | 0,65491 → 0,64450 | 0,65491 | 1,04 cm | 1,04 cm |
| SHM (BPOO-BOYLAT-0045) | −3,296 | 1,27878 → 1,26757 | 1,27850 (cote 1,26791) | 1,06 cm | 1,12 cm |
| SG 8 (BSOT-BOYLAT-0005) | −4,523 | 1,77342 → 1,76276 | 1,77342 | 1,07 cm | 1,07 cm |

## Passes, empreintes, mailles changées
Commandes, depuis `Pytheas\monde_production` : `.venv\Scripts\python.exe -m outils.monde_socle.base_terre --zone <z>`,
puis `base_fonds --zone <z>`.

| fenêtre | maître.gpkg | MNT avant → après | mailles changées |
|---|---|---|---|
| base_poole | 3f53d73e (inchangé) | 1abf1688 → e92a00a1 | 3 (les 3 bouées), aucune autre |
| base_southampton | a73a9195 (inchangé) | 7d8840e1 → aeca9e7b | 1 (SG 8), aucune autre |

- Deux passes aux mêmes octets, maîtres et MNT.
- Passe 2 : tous les contrôles de `base_terre` et de `base_fonds` passés, empreinte de la fiche comprise. En passe 1, seul
  le contrôle d'empreinte s'arrêtait, puisque la fiche portait encore l'ancienne.
- Mailles changées : comparaison maille à maille avec la copie des MNT d'avant.
- Fiches : empreintes et commentaires de `[mnt]` mis à jour. Commentaire de retenue de SG 8 dans `[mentions]` de
  base_southampton remplacé.

## Critère des bouées (recette transcrite)
- `bouees()` est une fermeture de `recette.controler`. En mode monde, elle lit `build\monde`, que je ne dois pas toucher et
  qui est ancien. J'ai donc transcrit ses lignes 1139–1153 sur le MNT de base :
  - fond = MNT à la maille de la bouée ;
  - mêmes ZH et PM95 (`surface`) ;
  - estran = DEPARE à DRVAL1 < 0 des dérivés existants (`build\derives\<z>\derives_u3.gpkg`, lecture seule, d'avant ce
    changement) ;
  - terre = LNDARE et SLCONS du maître.
- Avant : 4 anomalies (les 4 bouées), Poole 29 tolérés, Southampton 11.
- Après : **les 4 bouées tolérées sur l'estran** (classe à part de la recette, sans échec, pas « en eau »), Poole 32
  tolérés, Southampton 12.
- Aucun autre flottant des deux maîtres ne change de verdict : sortie identique ligne à ligne, hors ces 4 lignes.

## Coutures (`base_couture`, après la passe 2)
- Wight/Poole, Large Hurd/Poole, Poole/Southampton, Southampton/Solent : **passées toutes les quatre (code 0)**.
- MNT : mêmes chiffres qu'au journal `fusion_monde_base` § 2.
  - Wight/Poole : 5 mailles de mer à plus de 1 mm, 3,65 cm au plus.
  - Les trois autres : égales au bit.
- Poole/Southampton passe grâce au correctif de `base_couture` (16031fa), pas grâce à ce changement.
- Aucune maille changée n'est à 100 m du bord (`MARGE_RECTANGLE`) :
  - SHM est à 263 m du bord Wight/Poole, dans le contour de Poole ;
  - 36 et 34 sont à 3,5 km du bord Poole/Southampton ;
  - SG 8 est à 2,4 km du bord Southampton/Solent.
- Verdict des coutures inchangé. Leur partie « carte » est jugée sur les dérivés d'avant (non refaits).

## Non vérifié
- Recette du monde réelle (dérivés, cellules, grilles, monde) : à la chaîne de l'orchestrateur.
  - En particulier : que la DEPARE à DRVAL1 < 0 des dérivés refaits couvre encore les 4 bouées.
  - Que le niveau qui répond reste `fonds_25`. Si c'était le 13 (bilinéaire à 10 m), la marge tomberait à environ 0,8 cm,
    toujours sous la PM95.
- SHM est aussi dans le rectangle de base_wight (recouvrement x 494 000 à 495 000), où le MNT de Wight garde 1,27878 m.
  Les grilles prennent la base de la fenêtre dont le contour contient le point (Poole) : non vérifié sur un monde refait.

## Texte proposé pour docs/30_monde.md (§ 7.5.2, après « Balisage flottant de la base »)
> Un flotteur de balisage dont la maille porte un fond à la PM95 du lieu (eau rabaissée à elle par `base_fonds`) reçoit
> un chenal d'une maille dans `[[fonds.chenaux]]` de la fiche : axe de la bouée au centre de sa maille, largeur 1 m,
> profondeur `# ESTIME` = −(PM95 − ZH) + 0,01 m, le plus petit à la bouée et au centre ; le fond passe juste sous la PM95,
> la recette inchangée (ETDEL, 09/12/2026 : base_poole « 36 », « 34 », « SHM », base_southampton « SG 8 »).

## Références
Utilisés :
- tâche fusion_monde, décision d'ETDEL du 09/12/2026 ;
- journal `fusion_monde.md` (§ 2.4, question 1) et `fusion_monde_base.md` (§ 2 et 3) ;
- `docs/30_monde.md` § 7.5.2 (balisage flottant de la base), § 7.10.5 (port simulé fermé à la BM) ;
- `outils/monde_socle/base_fonds.py` (`fonds_chenaux`, écrêtage à la PM95, contrôles) ;
- `outils/monde_recette/recette.py` (`bouees`, `maille`, `fond`, `altitude_monde`) ;
- `outils/monde_socle/base_couture.py` ;
- `config/zones/base_poole.toml`, `base_southampton.toml`, `base_brighton.toml` (précédent d'une profondeur négative).

Utiles :
- `outils/monde_3d/grilles.py` (base au 15 et au 13, bilinéaire « eau seule ») ;
- `outils/monde_3d/generer.py` (`flottante`).
