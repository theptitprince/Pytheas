<!-- ETDEL © 2026 — rapport : essais à quai, marée 6 h et vent fort, après le correctif B (relevé, aucune correction) -->
# Essais à quai : marée 6 h et vent fort (relevé)

**Réponse** : aucun défaut relevé. Aucun fichier suivi modifié, aucun test ajouté. Le trafic « à quai » tient position, cap et fond sur 6 h de marée et sous 60 nd. Le navire joué stoppé, sans amarrage, n'est pas tenu : le courant, puis le vent, l'emportent.

## Méthode
- Copie `D:\CLAUDE_CODE\_SIMU\chantiers\quai_fond` (cdb3254, correctif B). Simulation réelle par `Monde.avancer` (RK4, pas de 20 ms), sans serveur ni port, donc pas de PID de serveur. Les PID des processus d'essai sont notés ci-dessous.
- Scripts dans le scratchpad `quai_maree_vent\` : `outil.py`, `lance.py` ; sorties dans `sorties\`. Lancés par `.venv\Scripts\python.exe -I` avec `sys.path[0]` = copie. Vérifié : `pytheas.__file__` = `D:\CLAUDE_CODE\_SIMU\chantiers\quai_fond\pytheas\__init__.py`, `hauteurs_pied_des_quais` présent. Ils n'ont pas lu `main`.
- Essais de 20 h 56 à 21 h 45, heure locale.
- Quai : quai 41 du Havre (face `quai 20000041`, pose des tests, première dent à 6,8 m), sur `manche`.
- **`port_2000` et `le_havre` ont une marée fixe** : non utilisées pour la marée.

## 1. Marée 6 h à quai (`manche`, E-Flexer, coefficient 95)
- **Réglage** : `maree_port = "Le Havre"`, `maree_pm_h` = heure de PM du port.
  - Cas A : `maree_pm_h` = −0,9. Descente de la PM à la BM : hauteur de marée de 7,79 à 1,02 m au-dessus du ZH.
  - Cas B : `maree_pm_h` = 5,5. Montée de la BM à la PM : de 1,01 à 7,94 m.
- **Attendu** : § 9.3 (à quai : « tient sa position », « à basse mer il s'échoue et se fige comme tout navire ») ; § 5.8 (pied des faces de quai, B : le fond n'est jamais rendu moins profond). Ni échouage ni figeage à tort, navire immobile.
- **Trafic « à quai »** (PID 27880 cas A, 5444 cas B ; relevé toutes les 15 min) :
  - dérive en position : 0,000 m ; cap : 0,000° (au bit près, 6 h) ; statut `a_quai` ; jamais figé ; aucun événement.
  - hauteur sous quille (`hsq`, d = 6,4 m) : A de 10,69 à 3,92 m ; B de 3,91 à 10,84 m. Minimum 3,86 m à la BM : pas d'échouage, la BM de cette marée laisse 3,9 m sous la quille.
- **Navire joué, machine stoppée, ordres nuls** (vitesse 0, `regime = "autopropulsion"`, E-Flexer à pas variable : `regime_tr_min = 0` impossible ; PID 30420 A, 29824 B). Le joué n'est pas tenu, il est emporté :
  - A : courant de marée de 0,07 m/s vers le large ; à 30 min, 106 m au large. Le joué touche une bouée (LHV-BCNCAR-0001, à 20 min) et s'échoue à 31 min sur un haut-fond de 6,4 m, à 109 m du quai, marée à 7,6 m. Figé « echouage », cap +0,3°.
  - B : le courant de flot (jusqu'à 0,2 m/s) le plaque sur la face et le fait glisser de 117 m le long du quai (contact « ouvrage » permanent, écart ≤ 0 m, pas de figeage). À 3,5 h il quitte le quai et s'échoue à 4,26 h sur le même haut-fond (6,4 m), à 133 m de sa pose. Il reste figé alors que l'eau remonte : `hsq` de 0,08 à 0,25 m, positif ; c'est la règle du figeage, libération par l'instructeur.
  - Dans les deux cas, l'échouage a lieu loin du quai, sur le haut-fond du plan d'eau, pas au pied de la face.
- **Joué plaqué au quai par un vent de 25 nd** (même navire ; vent du large ; 6 h ; PID 21024 A, 16504 B), pour éprouver le fond à la face pendant toute la marée :
  - A : ni figé ni échoué ; écart ≤ 0,01 m ; `hsq` identique à celle du trafic (10,69 à 3,92 m) ; glisse de 83 m le long de la face (courant et vent le long du quai, aucun frottement).
  - B : ni figé ni échoué ; `hsq` de 3,86 à 10,84 m ; glisse de 60 m.
  - Aucun événement dans les deux cas.
- **Preuve** : sorties `sorties\maree_A_trafic.txt`, `maree_B_trafic.txt`, `maree_A_joue.txt`, `maree_B_joue.txt`, `maree_A_joue_vent25.txt`, `maree_B_joue_vent25.txt`.

## 2. Vent fort à quai (même quai, niveau moyen fixe `maree_m` = 4,79, donc sans courant ; 30 min)
- **Navire** : `peche_chalutier`, le plus petit déplacement du catalogue (Lpp 15 m, B 7 m, d 2,6 m, 119 997 kg). Le fardage n'a pas été comparé aux autres navires. Posé à 3 m du flanc, accosté par le serveur pour le trafic (cap de la face, écart nul), à 1 cm de la face pour le joué.
- **Vent** : uniforme de 40 puis 60 nd, direction calculée sur la normale de la face (vers le quai : du côté de l'eau ; écartant : du côté de la terre), rafales du scénario par défaut.
- **Attendu** : § 9.3, un navire « à quai » tient sa position et n'est figé par aucun ouvrage, mais s'échoue et se fige comme tout navire à basse mer. Pas de règle écrite pour le vent, ni pour le navire joué non amarré (amarrage : jalon 0.35.0).
- **Obtenu** :

| Cas | Dérive max | Cap max | Statut, contact, fond |
|---|---|---|---|
| Trafic, vent 40 et 60 nd, vers le quai ou écartant (4 essais, PID 28924, 596, 9060, 8392) | 0,000 m | 0,000° | `a_quai`, jamais figé ; position et cap au bit près ; `hsq` 11,49 m |
| Joué, 40 nd vers le quai (PID 14508) | 21,9 m le long de la face | 0,07° | contact « ouvrage » permanent, écart −0,04 à −0,09 m ; vitesse ≤ 0,02 m/s ; non figé ; pas d'échouage |
| Joué, 60 nd vers le quai (PID 30688) | 22,3 m le long de la face | 0,08° | écart −0,09 à −0,20 m ; non figé ; pas d'échouage |
| Joué, 40 nd écartant (PID 30236) | 498 m | 11° | quitte le quai ; 87 m à 120 s, 438 m à 10 min ; s'échoue à 574 s sur la berge d'en face, « fond de 0.0 m » ; figé |
| Joué, 60 nd écartant (PID 9796) | 499 m | 10,7° | idem ; figé à 378 s |

- **Remarque** : le joué plaqué glisse de 1,2 cm/s le long de la face à 40 nd (environ 22 m en 30 min). La force du vent a une composante longitudinale et la face est sans frottement. Je n'ai pas cherché si c'est un défaut ; ce n'est pas le fond.
- **Preuve** : `sorties\vent_<40|60>_<vers_quai|ecart>_<trafic|joue>.txt`.

## Non vérifié
- Le fardage n'a pas été comparé entre navires : « le plus petit » = le plus petit déplacement.
- Rafales du scénario par défaut, non réglées ; courant réglé nul ; une seule marée (coefficient 95, port Le Havre).
- Serveur réel, `--enregistrements` et Godot : non lancés (simulation par `Monde.avancer`, comme les tests du correctif B).
- Un seul quai (quai 41), une seule pose (la dent à 6,8 m).
- Rejeu au bit près non repassé pour ces essais.
- Zones à marée fixe (`port_2000`, `le_havre`) non essayées en marée variable.

## Références
**Documents utilisés** : `CLAUDE.md` ; `.claude/taches/quai_maree_vent.md` ; `.claude/taches/journal/quai_fond_face.md` ; `docs/50_postes.md` § 9.3 ; `docs/10_physique.md` § 5.8 ; `pytheas/serveur/monde.py`, `contacts.py`, `environnement/champs.py`, `maree_monde.py` ; `tests/scenarios/test_trafic_a_quai.py` (poses, `exercice_pose`).

**Documents utiles** : `docs/00_cadre.md` § 4.5, § 4.8 ; `docs/90_organisation.md` § 15 (jalon Amarrage) ; `monde/manche/maree/ports.json`.
