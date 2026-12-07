Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`, puis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` le § 7.12.1 (« Grilles du relief et des fonds »), § 7.8.2 et les questions ouvertes 27 et 34, puis les comptes rendus `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_fonds_base_etude.md` (§ 3, le raccord ; scripts dans `journal\fonds_base_etude\`, `raccord.py`) et `monde_recette_fonds_25.md`. Tu travailles pour l'orchestrateur du monde dans `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (dépôt Monde, branche `chantier/3D`, 547fd58).

## C'est une étude : tu ne modifies rien
Aucun fichier du dépôt, rien sous `build/` (pas même `build/derives/`), aucun commit, aucun téléchargement. Scripts et sorties dans ton scratchpad ; les outils du dépôt s'importent et s'appellent avec une sortie redirigée vers le scratchpad. `build/monde/` (2dfed40bc54f) et les maîtres sont lus seulement.

## Le constat
Après la base à 25 m pour le moteur, la recette du monde ne relève plus que 169 mailles (15 : 8, 13 : 161 ; 205 en lecture du moteur) où la carte de la base `XX3SEINE` est plus profonde que le fond du monde, au raccord : le MNT d'un maître pris hors de son contour (surtout `seine_estuaire`, Seine vers 618 300 / 465 700 ; plage du Havre vers 603 080 / 472 890) et la base interpolée à 10 m au niveau 13 (Sainte-Adresse). L'étude a chiffré R1 + R2 (MNT des maîtres limités à leur contour, plancher de la carte) : 0 écart, mais 4 835 ha de MNT fin perdus et une marche de 12,5 m au plus au contour. ETDEL veut d'abord voir chiffrée l'autre voie.

## Ce que l'étude doit chiffrer : R3, la carte de la base refaite avec les MNT des maîtres
La carte suit le fond le plus fin : les dérivés de bande 3 de la base (`derives_u3`, DRVAL1, isobathes) et la cellule `XX3SEINE` sont tirés d'un MNT de la base où les MNT des maîtres remplacent la base là où ils existent (contour et au-delà, comme les grilles du monde les prennent), au lieu du MNT de la base seul. Le monde ne change pas.
Rends :
1. Écarts restants de la règle « carte ≤ fond » contre le monde 2dfed40bc54f (lecture à la maille et lecture du moteur, par niveau ; mailles et points d'isobathe), dont les 65 de Sainte-Adresse (base bilinéaire au 13) : si R3 ne les règle pas, la plus petite mesure qui les règle, chiffrée de même.
2. Ce que la carte change : surfaces de DEPARE dont DRVAL1 change, bancs ou hauts-fonds apparus ou disparus, trait de côte de la carte déplacé (ha, m au plus) ; la cellule refaite passe-t-elle les contrôles de l'exporteur (`exporteur.controler`) et reste-t-elle sous ses limites (nombre d'enregistrements) ; réédition de `XX3SEINE` (édition 2).
3. Ce que cela change aux outils et à la production : quels fichiers (`base_fonds`, `derives`, fiche de la base…), l'ordre (la base dépendrait des maîtres), la durée.
4. Ta recommandation entre R1 + R2 et R3 (ou un mélange), en une phrase, avec ce qu'elle laisse d'écart et ce qu'elle coûte ; puis les choix qui reviennent à ETDEL.

Rien n'est inventé : chaque chiffre vient d'un calcul refait, dont tu donnes le script (copie-le aussi dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\raccord_etude\`). Si R3 ne se chiffre pas entièrement, dis ce qui manque et approche-le comme l'étude a approché D.

Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis `chantiers\3D`.

## Ajout (ETDEL, 18/11/2026) : variante T, la « toile »
Le long du bord des données fines, hors du contour des maîtres, une surface est tendue entre le MNT fin et la base (fondu avec la distance au bord), le monde seul étant retouché (préférence d'ETDEL). T1 : largeur L = max(Lmin, |marche| / pente), pentes tirées de celles des fonds de la base (`# ESTIME`), distribution des largeurs rendue. T1b : comme T1, fond de la bande borné au plancher de la carte de la base. La bande n'entre jamais dans un contour, ne touche aucun `DRGARE_A`, ne dépend que de la position. Mêmes chiffres que pour R3, plus la marche avant et après. Compte rendu porté à 70 lignes.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_raccord_etude.md`, 50 lignes au plus : constat, R3 chiffré, comparaison avec R1 + R2, recommandation, choix d'ETDEL, douteux, références. Ta réponse finale : dix lignes au plus.
