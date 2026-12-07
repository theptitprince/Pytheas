Rapport — vérification de la version testable « hors monde » et dossier d'essai (agent validation, 11/11/2026)

**En tête : ce qui bouge sans explication ou se contredit**
- ferry_hiroshima_maquette, E4-4 : le critère de y_s/L a changé dans le banc. Avant : « |y_s/L| ≤ 0,3, conforme (écart consigné résorbé) ». Maintenant : « ±10 % de −0,07, NON CONFORME » (non-conformité attendue). Aucun rapport du journal n'explique ce changement de code du banc.
- kvlcc2_l7 E4-6 et E-Flexer E4-10 : les écarts consignés citent maintenant leur § 5.13 et leur bande ; KVLCC2 E4-8 « départ à 90 % » n'est plus un écart consigné. C'est un changement de présentation du banc, aucun journal ne le décrit.
- Contradiction entre la consigne et le banc : `docs_decisions.md` § 5.13 dit « E4-10 en 28,5 s ±10 %, navire libre ; écart à 89,3 % retiré ». Le banc compare encore à 23 s à 24 nœuds imposés et consigne toujours l'écart à 89,3 %. `retour_pas_manoeuvre.md` a ramené 89,3 %, donc le retrait du § 5.13 (qui s'appuyait sur les 91,1 % de `propulsion_conformite`) n'a plus d'objet. À trancher par l'agent principal : § 5.13 ou banc (périmètre validation).

**1. Tests** (`pytest tests -q`, essais lents compris, 5 min 47 s) : 2 249 réussis, 18 échecs attendus, 0 échec. Échecs attendus restants : § 5.10 contact et figeage (2, chalutier 16 m) ; § 5.9 succion qui ne revient pas à 1 en eau profonde (1), N′_r de Kijima (3 chalutiers), 1 − t_P négatif (élancé, chalutiers 16 et 20 m), sillage négatif (3 chalutiers) ; § 5.2 couplage embardée-roulis du KVLCC2 (−4,6 %) ; § 8 : feu de mouillage du Côte d'Opale (2 k), licence du K (§ 8.5), B du chalutier (§ 8.3) ; § 10.2 trafic ajouté en pause ; § 10.3 édition de la zone dans session.json.

**2. Banc complet des 18 navires** (en parallèle, 10 min 13 s au plus ; rapports : `%TEMP%\verif_banc\<navire>\`). Non-conformités avant → après : 0 → 0 partout, sauf E-Flexer 0 → 2 et maquette 0 → 2. Ce sont les 4 attendues : E4-10 à 24 nœuds, régime 179,9 % et butée arrière non atteinte (pas −0,437) ; E4-4 y_s/L +0,00 contre −0,07, loi imposée et machine. Écarts consignés inchangés : KVLCC2 6, L7 2, maquette 4, E-Flexer 1. Aucun critère OMI perdu.
Ce qui a bougé, et le rapport qui l'explique :
- Essais J1 (avance, D_T, dépassements, de l'ordre de 0,01 Lpp et 0,3 à 0,7°) : Marco Polo, VLCC, K, Barfleur, Pride of Kent, chalutier usé. Cause : largeurs B prises sur les modèles reçus (`navires_feux_reimport.md` § 2).
- Arrêt d'urgence (y_s/L) et marche arrière établie : Blandine, élancé, Panamax, chalutiers. Cause : Y\* et N\* de Kitagawa (`propulsion_conformite.md` § 3). Le chalutier 16 m change de signe en E4-11 (abattée +286,5° → −83,8°, r +26,6 → −10,5 °/min, c'est un relevé) ; même cause, puisque sa fiche a été corrigée à la main.
- Marco Polo, arrêt 15,30 → 15,73 L (limite 20) ; élancé : limiteur de couple (§ 4 du même rapport). K, arrêt 13,91 → 14,57 L : la limite est 15, la marge n'est plus que de 3 %.
- KVLCC2 E4-8 : 14,8 → 15,0 lancements (recalage de k, § 5). E4-5 : 713 → 712 s (I0 par Gauss-Legendre, `retour_pas_manoeuvre.md` § 2).
- Essais nouveaux : E4-10 (lignes ajoutées, `eflexer_pas_regime.md`). E4-1 (continuité) et E4-2 (non-régression) n'existaient pas ce matin : la commande de ce matin ne comprenait pas `continuite non_regression`. Tous sont conformes.
- Côte d'Opale et Coraggio : identiques.

**3. Lancement réel, sans écran** (serveur seul + Godot `--headless` ; je n'ai pas lancé `python -m pytheas --cabine`, parce qu'il ouvre une fenêtre). Rôles tout_en_un, conning, vue3d, sondeur, feux, signaux, vue, rd33, ds80, fa170 et poste instructeur : 11 sur 11 connectés, 0 « SCRIPT ERROR », 0 erreur au bilan. Par client d'essai : prise de commande des 4 groupes accusée, barre et pas accusés. ×4 : 12,0 s simulées en 3 s ; ×20 : 60,0 s en 3 s ; pause : 0,00 s. Déplacement en marche accusé. Trafic ajouté puis retiré accusé.
Remarque : le scénario échoue l'E-Flexer sur la basse après environ 30 min (c'est voulu) ; ensuite, ordres et déplacements vers les petits fonds sont refusés, avec un message clair.

**4. Rejeu** de la session (186 s, 9 304 pas) : IDENTIQUE au bit près, 190 lignes, empreintes comprises. **Charge** 2 × 5 pendant 30 s : processeur 17,9 % d'un cœur (pointe 26,3 %), ordres en 1,13 ms de moyenne (95 % sous 3,7 ms, maximum 7,4 ms), retard max 8,2 ms, 0 erreur, 0 envoi sauté.

**5. Non-régression des plantages** : retrait (trafic déplacé et retiré en pause, puis reprise) : tout est accusé, le serveur répond encore. Droits : 12 réponses attendues. Drapeau 45 min puis réembrayage : aucune exception, u = 2,88 m/s après 300 s. Client tout_en_un : 5 accusés, 0 erreur. Aucun plantage.

**6. Construction** : `dist\` n'existait pas, donc il n'y avait rien d'ETDEL à préserver. Premier passage : les modèles d'export de Godot 4.7.2 étaient absents. Choix : je les ai installés par `installer_godot.ps1 modeles` (dépôt officiel de Godot), puis j'ai reconstruit. Copie sans écraser (`cp -rn`) de `monde\essai\` (avec `paquet\`) et des 18 navires : identiques à la source (`diff -r`). Pytheas.exe --help : code 0. Serveur de dist (zone essai, E-Flexer, ports libres, arrêté par --duree) : Phileas-Vue.exe, Phileas-Instruments.exe et Pytheas-Instructeur.exe en `--headless` se connectent, 0 « SCRIPT ERROR ».
Dossier d'essai : `D:\CLAUDE_CODE\_SIMU\Pytheas\dist\` (`Pytheas\` et `Phileas\`). Lancement :
`cd D:\CLAUDE_CODE\_SIMU\Pytheas\dist\Pytheas` puis `.\Pytheas.exe --scenario D:\CLAUDE_CODE\_SIMU\Pytheas\pytheas\banc_essais\scenarios\essai_eflexer_petits_fonds.toml`, puis `..\Phileas\Phileas-Vue.exe` et `..\Phileas\Phileas-Instruments.exe`. Le scénario n'est pas dans `dist` : `enregistrements\scenarios` est vide.

**Non vérifié** : l'affichage réel en fenêtre (rendu, cabine `--cabine`) ; l'APK Android (JDK et SDK absents, facultatif) ; mesure_charge sur dist. Je n'ai fait aucun commit, je n'ai modifié ni code ni consigne.

Références — utilisés : `CLAUDE.md` ; `.claude/taches/verification_essai.md`, `brief_corrections.md` ; journal : `propulsion_conformite.md`, `retour_pas_manoeuvre.md`, `eflexer_pas_regime.md`, `navires_feux_reimport.md`, `aleas_et_modules.md`, `docs_decisions.md`, `pride_of_kent_mat.md` ; `docs/10_physique.md` § 5.13. Utiles : `pytheas/commun/PROTOCOLE_RESEAU.md`, `installation/construire.ps1`.
