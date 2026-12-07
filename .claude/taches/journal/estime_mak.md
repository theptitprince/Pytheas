<!-- ETDEL © 2026 — journal estime_mak : tolérance ±10 % du temps de montée MaK, isobathe de sécurité ECDIS -->
# estime_mak (30/11/2026)

## 1. Code (chantier/estime_mak)
`pytheas/banc_essais/references.py` : commentaire seul. Au bloc E4-18 (l. 562), « Bande ±10 % (E4-8), à confirmer par ETDEL : ESTIME : ±10 % = écart relatif entre les 45 s du guide M 43 C et les 50 s du guide VM 43 C 08.2012 § 2.4 (même famille de moteurs) ; aucune tolérance publiée par MaK » ; même renvoi sur `E4_18_TOLERANCE`. Aucune valeur changée (`E4_8_TOLERANCE`, `E4_18_PALIER_S` = 50 s intacts). Essai concerné : E4-18, critère « ordre au Stop en combinateur → point 2 : 50 s ± 10 % ».

## 2. Texte à porter (agent principal, `docs\` non modifié ici)

### (a) `docs\10_physique.md`, § 5.13, puce E4-18 (l. 480)
Ancrage : fin de la puce, à la place de « bande à confirmer par ETDEL ». Remplacer par :
> bande ±10 % : ESTIME, écart relatif entre les 45 s du guide M 43 C et les 50 s du guide VM 43 C 08.2012 § 2.4 (même famille de moteurs) ; aucune tolérance publiée par MaK ; une mesure de bord d'ETDEL la remplace.

Même phrase à reprendre, en renvoi, pour l'extension à E4-17 et E4-8 : « ±10 % sur les durées = convention du banc (E4-8), ESTIME pour la machine MaK comme ci-dessus ; non publiée par les constructeurs ».

### (b) `docs\20_instruments.md`, question ouverte 41 (l. 255) et § 6.10 (alarmes, contour de sécurité)
Réécrire la question 41 :
> 41. **Profondeur de sécurité par défaut** : 30 m gardée, réglée à bord comme sur un vrai navire. Source secondaire (pratique constructeur, non prescription de norme) : Marine Insight, « Proper use of ECDIS safety settings », article Furuno : « The default safety contour if not specified by the mariner is set to 30m » ; Admiralty, « Understanding ECDIS beyond the default 30 m safety contour » : « many systems default to a 30m setting ». Non vérifié : IEC 61174, IHO S-52 PresLib 4.0 Partie I, manuels Furuno FMD-3200/3300, JRC, Kongsberg. Dans la zone d'essai, le scénario des petits fonds démarre déjà en Crossing Safety Contour (10 à 20 m au départ) : voulu.

Ancrage dans le § 6.10 (ou 6.7, là où le contour de sécurité est réglé) : ajouter « Isobathe de sécurité par défaut : 30 m (défaut constructeur, source secondaire, question 41), modifiable par le navigant. » La question 41 peut être vidée si ETDEL n'a rien à ajouter (la valeur est tranchée, sa source dite) ; sinon la garder avec « défaut : 30 m ».

## Références
Documents utilisés : `.claude\taches\journal\recherches_r1.md` (§ 2 et 3) ; `docs\10_physique.md` § 5.13 ; `docs\20_instruments.md` (question 41) ; `Pytheas\pytheas\banc_essais\references.py`.
Documents utiles : Caterpillar/MaK, VM 43 C Project Guide – Propulsion, 08.2012 § 2.4 ; guide M 43 C ; Marine Insight ; Admiralty.
