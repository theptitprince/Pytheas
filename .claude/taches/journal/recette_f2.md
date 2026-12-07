<!-- ETDEL © 2026 — journal de la recette F2 de main : appareillage réel de l'E-Flexer joué par les ordres de cabine (agent validation, 28/11/2026) -->
# Recette F2 : appareillage réel de l'E-Flexer joué (copie `chantiers\recette`, a21d6ab)

`pytheas.__file__` dans `chantiers\recette` (0.27.0). Serveur réel `python -m pytheas.serveur --scenario … --port-tcp 47960 --port-udp 47961 --enregistrements <scratchpad>\f2\enreg --pause`, monde `manche`. Client à moi : instructeur (accélération ×2, hors pause) et cabine `tout_en_un` (prise de commande, tous les ordres ; cette fenêtre reçoit le flux `etat`). Rien de corrigé ni de commité. Scripts, scénarios, sorties et sessions : `scratchpad\f2\` (`gen.py`, `client.py`, `lancer.ps1`, `analyse.py`, `scen\`, `sorties\`, `enreg\sessions\`).

**Poses** (`test_trafic_a_quai.py`, POSES) : E-Flexer accosté par le serveur (navire « a_quai »), puis joué posé 1 cm au large, arrêté.
- Joannes Couvert : 470 698,9 / 606 047,6, cap grille 279,64°.
- Quai 41 (`quai 20000041`) : 471 245,6 / 604 549,1, cap grille 83,19°.
- Tribord à quai dans les deux cas. Marée coefficient 95, PM du Havre à t = 0.
- Vent nul, puis 20 nœuds venant de la normale de la face côté eau (190,8° vrai à Joannes Couvert, 354,3° au quai 41), publié à 10,29 m/s dès t = 0. Rafales par défaut (1,23).

**Ordres de cabine** (tous accusés, aucun refus avant un figeage) :
- à 2 s : mode manœuvre et `propulseurs_choisis` 7 ;
- à 5 s : propulseurs −1 (étrave sur bâbord), pas bâbord +0,3, tribord −0,3, barre 35° à tribord ;
- milieu du flanc à 20 m de la face : propulseurs 0, barre 0, levier −0,5 ;
- après 100 m : levier +0,5 ;
- après 250 m (Joannes Couvert) ou 120 m (quai 41) : levier 0 pendant 20 s.

**Reprise unique avec vent (« b »)** :
- décollage jusqu'à 30 m ;
- arrière avec les propulseurs tenus (pas bâbord −0,3, tribord −0,7) ;
- avant +0,5 avec 10° de barre à tribord et les propulseurs tenus ;
- arrêt par l'arrière (−0,5), client connecté jusqu'à l'arrêt.

## Points
| Séance | Décollage | Arrière 100 m | Avant | Fin |
|---|---|---|---|---|
| jc_v0 | milieu à 20 m à 49,2 s, cap 266,6° | à 114,0 s, milieu à 23,4 m | 250 m à 269,2 s | arrêt, jamais figé |
| jc_v20 | milieu à 20 m à 55,7 s | à 120,3 s, milieu ramené à 13,9 m par le vent | pas d'erre avant : u = −0,81 m/s au figeage | figé « ouvrage » à 157,5 s, 0,486 m/s |
| jc_v20b | milieu à 30 m à 70,8 s, cap 260,3° | à 143,8 s, milieu à 48,8 m | 200 m à 257,4 s, 3,78 m/s, cap tombé vers 241° (ma barre) | figé « echouage » sur l'autre rive à 271,7 s, 3,22 m/s |
| q41_v0 | milieu à 20 m à 45,4 s, cap 70,1° | à 110,0 s, milieu à 25,2 m | 124 m à 239,2 s | figé « echouage » à 262,1 s, 3,88 m/s, l'avant sur la terre au fond de la darse, après mes ordres |
| q41_v20 | milieu à 20 m à 52,2 s | à 116,6 s, milieu ramené à 15,9 m | 121 m à 251,8 s, flanc plaqué sur la face (écart −0,01 m) | figé « ouvrage » (retour de darse) à 278,4 s, 3,30 m/s, après mes ordres |
| q41_v20b | milieu à 30 m à 66,5 s | à 139,4 s, milieu à 50,5 m | 120 m à 229,3 s, cap parti au nord (ma barre) | figé « echouage » au nord de la darse à 244,7 s, 2,65 m/s |

### Verdicts par relevé
| Relevé | Verdict |
|---|---|
| Aucun figeage à tort | **passé** |
| Contacts annoncés à la cabine | **passé** |
| Contacts au journal de session | **défaut mineur** (épisode bref non journalisé) |
| Eau sous quille | **passé** ; une remarque |
| Trajectoire | captures faites ; manœuvre avec vent **à voir par ETDEL** |
| Rythme du serveur au quai 41 | **à voir par ETDEL** |

- **Aucun figeage à tort.** Aucun figeage pendant un décollage ni le long d'une face. Écrasement de pénalité (forme de coque du serveur) : au plus 2,9 cm à Joannes Couvert, 5,2 cm au quai 41 sans vent, 13 cm avec vent. Les six figeages ont une cause juste et un objet juste :
  - jc_v20 : vitesse normale recalculée depuis l'état publié au point de contact (x = +64 m, tribord) : v + r·x = 0,279 + 0,00343 × 64,4 = 0,50 m/s, contre 0,486 au journal. Le vent a ramené le navire sur le quai pendant l'erre arrière.
  - Les quatre autres viennent de ma route : marche avant trop longue, ou barre trop forte dans la reprise. Le serveur tournait encore 6 s après la déconnexion du client (q41_v0, q41_v20).
  - Échouage sur une rive sans face d'ouvrage, l'avant à terre, conforme à la question 6 du document 10. Par exemple q41_v0 : cote −9,3 m au ZH à x = +101 m. Au même pas, le sondeur publie 7 à 11 m sous la quille aux transducteurs : rive verticale.
- **Contacts annoncés à la cabine.**
  - Figeage reçu 3 pas après l'événement (7878 contre 7875, jc_v20). L'ordre suivant est refusé avec le motif en clair.
  - Échouages : alertes `a_terre` et `echouage` reçues au même état que le figeage.
  - Alertes `a_terre` brèves au quai 41 avec vent (navire plaqué sur la face, dents du fond, § 5.8) : 5 épisodes reçus par la cabine (213,98–215,14 ; 239,88–240,22 ; 249,88–250,80 ; 260,86–261,02 ; 271,36–272,06 s).
  - Contacts lents (sous 0,4 m/s) : ni alerte ni événement, comme le veut la règle (`contacts.py:152-159` ; événement au figeage seulement, `:212`).
- **Contacts au journal de session : défaut mineur.**
  - Le journal (`anomalies.jsonl`) n'a que 4 épisodes sur 5. Celui de 260,86 à 261,02 s (0,16 s, deux états publiés) manque.
  - Cause : les alertes ne sont examinées que tous les `PERIODE_EXAMEN` = 0,2 s (`journaux.py:164`, examen à `:776`, entrée et sortie à `:990-996`), contre 0,1 s pour la publication. Une alerte plus brève que 0,2 s peut échapper au journal, donc au rejeu des alertes et au poste instructeur qui le lit.
- **Eau sous quille.**
  - Méthode : sondeur publié (`etat.sondes`, avant et arrière) contre cote du fond (grille physique) + marée publiée − 6,4 m aux transducteurs ±50,625 m.
  - Au repos, identique au centimètre : 10,84 m au quai 41, 11,64 m à Joannes Couvert.
  - En route, de 0 à −0,09 m sur 41 à 102 points par séance. Le résidu croît avec la vitesse : −0,01 m à 9,4 nœuds par 18 m d'eau, −0,07 m à 7,8 nœuds sur le haut-fond de la darse. Squat non recalculé : cause non attribuée.
  - `hsq` ≤ min(`sondes`) partout, sauf un point : remarque 1.
- **Trajectoires** : `D:\CLAUDE_CODE\_SIMU\captures\recette_main\f2_jc_v0.png`, `f2_jc_v20.png`, `f2_jc_v20b.png`, `f2_q41_v0.png`, `f2_q41_v20.png`, `f2_q41_v20b.png`. On y voit les faces d'ouvrage, le milieu du navire et la coque toutes les 20 s, en rouge quand elle dépasse une face de plus de 5 mm.
  - Avec vent, le décollage et les 100 m d'arrière tiennent quand les propulseurs restent en service (« b » : milieu à 49–50 m). Ma marche avant a mal fini dans les deux reprises.
  - Je m'arrête là, comme prévu : la manœuvre avec vent plaquant est **à voir par ETDEL**.
- **Rythme du serveur au quai 41 : à voir par ETDEL.**
  - Joannes Couvert : retard au plus 0,02 s à ×2 (trois séances).
  - Quai 41 : retard final 26 s (q41_v0, à partir de 182 s), 130 s (q41_v20) et 123 s (q41_v20b), avec `retard_debut` journalisé. Par tranches de 10 s, q41_v20b n'avance qu'à ×0,64 à ×1,6 du temps réel, sous le temps réel dès le départ. jc_v20b, lancé juste avant et dans les mêmes conditions de charge, a tenu ×2.
  - Mesure hors serveur (`monde.avancer()`, 500 pas, navire au repos) : 7,7 ms par pas (quai 41, vent nul) et 8,8 ms (20 nœuds), contre 5,5 et 2,8 ms à Joannes Couvert.
  - Cause non établie. Le PC portait aussi d'autres processus Python lourds, qui ne sont pas à moi (5,9 Go et 1,5 Go). Aucune erreur ni aucun avertissement au journal du serveur ni sur stderr.

## Remarques (pas des défauts établis, à voir par ETDEL)
1. **`hsq` à cinq points.** q41_v0, 258,5 s, 4 m/s, au-dessus du haut-fond de la darse : `hsq` 7,55 m publié, sondeur avant 7,31 m. Profil relevé sous la quille : 7,01 m à x = +60 m, entre les points de carène (`environnement/uniforme.py:54-57`). La hauteur sous quille, qui sert à l'alerte et au figeage « echouage », peut manquer d'environ 0,5 m un fond plus haut entre ses points.
2. **Forme de coque des contacts.** Le contour du serveur (`physique/contact.py:58-63`, `CONTOUR_COQUE`, forme générique de la carte de Phileas) a une demi-largeur de 8,3 m au tableau arrière, contre 13,9 m pour B.
   - Avec un rectangle Loa × B, le coin arrière tribord passe 4,8 m derrière la face à Joannes Couvert (jc_v0, plus de 2 m de 28,8 à 162 s ; 4,5 m pour jc_v20) et 4,9 m au quai 41 (4,6 m avec vent). Avec le contour du serveur : 3 à 13 cm.
   - Mes décollages pivotent sur l'arrière appuyé au quai : ils ne tiennent qu'avec cette forme. Le tableau d'un roulier est large : l'écart est donc entre 3 cm et 4,9 m selon la forme réelle de l'E-Flexer, non publiée.
3. **Point d'échouage.** Le figeage « echouage » porte le milieu du navire (`contacts.py:271-273`), pas l'endroit touché. q41_v0 : l'avant est sur la terre, le point publié est au milieu, 107 m en arrière.
4. **Vitesse au départ à quai.** Le joué part avec une vitesse fond non nulle :
   - Joannes Couvert : u 0,016, v +0,039 m/s, vers le quai (2,2 cm d'écrasement à 1,4 s, sans événement) ;
   - quai 41 : u −0,011, v −0,097 m/s, vers le large.
   - Cause probable : le courant de marée au départ (navire en équilibre dans l'eau, `exercice.py:873-887`). Non vérifié.

## Non vérifié
- Aucune cabine Godot : ordres et réception passent par le protocole. Le sondeur NMEA (`fe700`) ne peut pas s'ouvrir à côté d'une `tout_en_un`, qui est exclusive : seul `etat.sondes` est comparé.
- Les manœuvres sont les miennes, pas celles d'ETDEL. Une seule marée ; rafales par défaut ; enfoncement en eau moins dense non compté dans l'attendu.
- Les figeages survenus après la fin des ordres (q41_v0, q41_v20) n'ont pas été reçus par la cabine, déjà déconnectée : ils ne sont qu'au journal.
- Pas de rejeu de ces séances. Cause du retard au quai 41 non isolée.

## PID
- Serveurs lancés et arrêtés (`taskkill /PID … /T /F`) : 23548 (jc_v0), 14940 (jc_v20), 25908 (q41_v0), 13916 (q41_v20), 12396 (jc_v20b), 21644 (q41_v20b). Aucun Godot.
- Plus rien n'écoute sur 47960/47961. `git status --porcelain` de la copie : vide.

## Références
**Documents utilisés** :
- `CLAUDE.md` ; `.claude\taches\recette_finale.md`, `recette_commun.md`, `journal\recette_a1.md` ;
- `pytheas\commun\PROTOCOLE_RESEAU.md` (§ 3.1, `ordres`, `etat`, `instruments`) ;
- `docs\10_physique.md` § 5.8, § 5.10, questions 6 et 11 ;
- `navires\ferry_eflexer\navire.toml` ; `tests\scenarios\test_trafic_a_quai.py` (poses) ;
- code lu : `serveur\contacts.py`, `serveur\physique\contact.py`, `serveur\physique\petits_fonds.py`, `serveur\journaux.py`, `serveur\reseau.py` (`flux_session`), `serveur\scenario\exercice.py`, `serveur\environnement\uniforme.py`, `commun\zone.py`.

**Documents utiles** : `docs\00_cadre.md` § 4.5, § 4.8 ; `docs\recherches\j6a_contacts_accostage.md`.
