<!-- ETDEL © 2026 — journal de la passe de mesure de la chaîne du monde manche, tâche fusion_monde, point 4 -->
# fusion_monde, passe de mesure de la chaîne (08/12/2026)

## État pour une reprise
- Étape en cours : **3, `monde`**, lancée à 17 h 27 (≈ 77 min attendues ; verrou `build\verrous\chaine.verrou` posé).
  Étapes 1 et 2 acquises (tableau).
- Commandes, depuis `Pytheas\monde_production`, chacune avec `SIMU_SOURCES=D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\sources_monde`
  et `PYTHONPATH=D:\CLAUDE_CODE\_SIMU\chantiers\fusion_monde\Pytheas`, par `.venv\Scripts\python.exe -m` :
  1. `outils.monde_3d.grilles --controle`
  2. `outils.monde_socle.maree_cours_eau --controle`
  3. `outils.monde_3d.monde`
  4. `outils.monde_3d.donnees_moteur --monde --controle`
  5. `outils.monde_s57.paquet --monde --controle`
  6. `outils.monde_recette.recette --monde`
  7. `outils.monde_recette.octets --build-avant build\sauvegardes\E_0fc43c5735c4 --build-apres build --toml-avant f3079be --zones seine_aval,base_poole,base_southampton,base_solent`
- Ne refaire que les étapes sans empreinte ci-dessous. Pas de preuve ce soir, pas de copie figée (chaîne non conforme attendue).

## Étapes
| # | Étape | Fin | Durée | Verdict | Empreinte |
|---|---|---|---|---|---|
| 1 | `grilles --controle` | 17 h 24 | 2 min 41 s | passé (code 0) | grilles de 15 : 232 écrites, 20 non écrites (aucune maille sans source) ; 13 : 62 ; 11 : 115 ; 9 : 26 ; contrôles : contours égaux au MNT maître au bit près (6 maîtres dont seine_aval 211 810 mailles), toile 194 291 mailles toutes en mer de la base, chaque maille à une seule tuile à chaque niveau, 2 000 mailles tirées par niveau égales au bit, fonds_25 de 24 tuiles de 9 aux mêmes SHA |
| 2 | `maree_cours_eau --controle` | 17 h 27 | 2 min 47 s | passé (« Contrôles passés », code 0) | PM95 aux nœuds face à `maree/PM95.f32` −0,17 à −0,00 m ; écluses et bief à courant nul ; images dans `_SIMU\captures\maree_seine` |

## Références
- Documents utilisés : `.claude\taches\fusion_monde.md` (point 4) ; journal `fusion_monde.md` (§ 2) ; `docs\30_monde.md` (§ 7.8.1, § 7.10, § 7.12.1) ; `.claude\taches\reprise_E_02_12.md`.
- Documents utiles : `outils\monde_s57\paquet.py` (docstring) ; `outils\monde_recette\octets.py` (docstring, classes).
