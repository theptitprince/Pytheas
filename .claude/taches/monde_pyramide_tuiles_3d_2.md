Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Suite de la tâche `monde_pyramide_tuiles_3d.md` (agent `monde_3d`, mêmes lectures, même périmètre : `outils/monde_3d/monde.py` et, le moins possible, `construire_blender.py`, dans `D:\CLAUDE_CODE\_SIMU\chantiers\3D` ; sorties sous `build/monde/` seulement ; aucun commit, aucun téléchargement ; les grilles `altitude.*` ne se réécrivent pas).

## 1. Le contrôle du monde entier échoue
L'orchestrateur a lancé `python -m outils.monde_3d.monde --controle` sur tout le monde (14 min) : la production passe (162 tuiles, 190 `.glb`, deux passes aux mêmes SHA-256 sur 191 fichiers, index, terrain de 132 tuiles, bords communs, 407 `id_monde` une fois), mais le dernier contrôle s'arrête :
```
File "outils\monde_3d\monde.py", line 461, in controler_ouvrages
    assert apparies(neuf, ancien, 1e-3).all() and apparies(ancien, np.concatenate([p for p, _ in paquets]), 1e-3).all(), nom
AssertionError: PDM-LNDARE-0047
```
Journal complet : `C:\Users\Etienne\AppData\Local\Temp\claude\5c1cbbfa39c7d54f\80d9780f-0290-4dc7-af6b-9d7d2d21d1f9\scratchpad\controle\monde_3d.log`. Tes neuf tuiles d'essai ne portaient pas cet objet.
- Trouve la cause, chiffres à l'appui (où est l'objet, dans quelles tuiles, quels sommets ne s'apparient pas, de combien, dans quel sens : neuf sans ancien ou ancien sans neuf), puis fais passer le contrôle sur **tous** les objets du Havre et de Port 2000, sans l'arrêter au premier : il liste tous les objets en écart avant de s'arrêter.
- Si la cause est dans `monde.py` : corrige-la à la racine. Si l'écart est légitime (l'ancien découpage et le nouveau ne peuvent pas donner les mêmes sommets pour cet objet, par exemple une cote de terrain prise autrement), ne desserre pas la tolérance : dis pourquoi, nomme les objets admis un par un dans le contrôle avec leur motif, et donne l'écart mesuré de chacun.

## 2. Correction de la consigne : les ouvrages vont dans la tuile la plus fine présente
La tâche disait « seulement dans les tuiles de niveau 15 » ; le contrat dit « au niveau le plus fin présent ». L'estuaire est tenu au niveau 13 : ses digues et ses appontements (les 44 objets de `seine_estuaire` listés « hors des tuiles de 15 ») doivent être construits. Donc : `ouvrages.glb` et `flottants.glb` dans la tuile **la plus fine écrite qui porte l'objet** (niveau 15 s'il y en a une, sinon niveau 13 ; jamais aux niveaux 11 et 9), un morceau n'étant jamais construit deux fois (pas dans la tuile de 13 là où une tuile de 15 écrite le porte). Le terrain sous une dalle au niveau 13 : dis ce que tu fais et pourquoi (même question que ton choix au niveau 15). Ce qui reste hors de toute tuile de 15 ou de 13 écrite est listé comme aujourd'hui. Les contrôles suivent (chaque `id_monde` une fois, morceaux sommés, deux passes).

## 3. Éprouve
Sur les tuiles qui portent `PDM-LNDARE-0047`, sur trois tuiles de 13 de l'estuaire qui portent une digue (dont une voisine d'une tuile de 15), et sur tes neuf tuiles d'avant ; `--controle` sur elles. Ne lance pas le monde entier : l'orchestrateur le relancera.

## Compte rendu
À la suite de `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_tuiles_3d.md`, une section « Monde entier et ouvrages au niveau 13 (17/11/2026) », 35 lignes au plus : la cause de l'échec et sa preuve, ce qui a changé, les objets admis en écart s'il y en a, les ouvrages de l'estuaire maintenant construits et ceux qui restent dehors, la sortie des contrôles, ce qui est douteux. Ta réponse finale : huit lignes au plus.
