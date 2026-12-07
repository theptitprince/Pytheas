<!-- ETDEL © 2026 — tâche monde_quai_c_derives (agent monde_s57) -->
# Quai C (5540bc0) : dérivés, cellules et contrôle carte/MNT sur les trois maîtres changés

Tu tournes sans personne pour te répondre : ne pose aucune question. Ponytail ultra. **À rendre avant 12 h 30** le 29/11/2026, commité s'il y a quelque chose à commiter. Vérifie l'heure avec `date`.

## Cadre
- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\quai_c`, branche `chantier/quai_c`, tête 5540bc0. Elle n'a pas de `build\` et ne doit avoir aucune jonction.
  - Copie dans un `build\` de la copie les seules entrées utiles, depuis `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine\build\`, **en lecture seule**. La chaîne C y tourne : n'y lance rien et n'y écris rien.
  - Si une entrée de fusion_seine est en cours d'écriture, prends-la dans `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest_253\build\`, la copie au repos du monde 3b7a7c50344c, elle aussi en lecture seule.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **Journal du code** : `.claude\taches\journal\monde_quai_c_code.md`.

## Condition de l'orchestrateur général, pour que le quai C entre dans la chaîne D
Sur les trois maîtres changés (le_havre, port_2000, seine_estuaire), en deux passes aux mêmes octets :
- `outils.monde_s57.derives --zone <z>` passe, avec son contrôle « carte jamais plus profonde que le MNT » ;
- `outils.monde_s57.exporteur --zone <z>` passe, avec ses contrôles.

## À faire
1. Lance les deux passes sur les trois zones.
2. Compare les dérivés à ceux de 9896e34 (`fusion_seine\build\derives\<zone>\` tels qu'au monde 3b7a7c50344c, ou la copie de manche_angl_ouest_253) par lecture des couches. Donne :
   - la liste des DEPARE et DEPCNT changées (FIDN ou position, et la nature du changement) ;
   - le plus grand écart de DRVAL1 ;
   - les SOUNDG changées.
3. Donne les cellules qui changent (SHA-256 avant et après).
4. Si un contrôle échoue, **arrête-toi** et dis lequel, où, et de combien. Ne corrige rien.

## Compte rendu
Ajoute 10 lignes au plus à la fin de `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_quai_c_code.md` :
- le verdict ;
- les deux passes ;
- la liste des objets changés ;
- les cellules changées.

Réponse finale en trois lignes.
