<!-- ETDEL © 2026 — compte rendu de la tâche phileas_abri_mer (agent rendu3d) -->
# Vue 3D : mer d'un monde, abri et teinte (24/11/2026)
Copie `chantiers\pyramide_phileas`, `chantier/pyramide` : commits **5e1b8c3** et **9802369**, 6 fichiers. Identité theptitprince, sans mention de l'outil, pas de push. Serveur : `chantiers\abri_mer` en lecture seule (`pytheas.__file__` vérifié ; `find -newer` sur la copie : aucun fichier écrit), ports 47340/47341.
## Fait
- Protocole : `ROLE_FICHIER_MER`, et `"carte/mer/"` en dernier dans `PREFIXES_SECONDAIRES` ; `client_pytheas.gd` veut l'index avec le décor 3D et le livre par `index_paquet_recu`.
- Bloc de 3 × 3 pièces autour de la pièce du navire, demandé quand le navire en change. Assemblé par `blit_rect` en une image R8 de 1 536², en 1 à 5 ms ; une pièce absente vaut 255.
  - Le bloc garantit 12,8 km. Les rayons du fetch (`abri.gd`) sont bornés à une pièce : au-delà, haute mer, sans saut au changement de bloc. L'abri local du shader (3 km) tient dedans.
- Une seule texture fait le masque et les fonds : cote = r·x + y (`codes_fonds` ; (1, 0) pour la grille publiée).
  - Terre : code 0, ou cote + marée ≤ 0. Le shader le teste par `texelFetch` ; `abri.gd` par un seuil de code, et refait le fetch quand la marée change ce seuil.
  - Teinte : la loi de `mer.gdshader` est inchangée et passe par `profondeur_fonds`.
- Au premier bloc, la mer est rétablie d'emblée avec son fetch : rien n'attend une pièce qui manquerait.
- L'index est gardé pour l'empreinte de son paquet, car `poste.gd` branche la vue 3D (relecture de l'index) avant `afficher_zone`.
- Règles 4 et 2 écrites en commentaire de `_charger_mer`. Rien ne s'active sans le rôle `mer`.
## Preuves (toutes sur 9802369)
1. **Miroir du protocole** :
   - `verifier_protocole` : conforme (202 / 239), comme avant la modification (les rôles sont libres).
   - `test_protocole.py` de `abri_mer`, lancé sur ma copie par un greffon pytest (`phileas_ici.py`) : 448 passés, 0 sauté, constantes Python/GDScript comprises.
2. **Captures** : `captures\abri_mer\00_planche.png` en tête, puis `avant_*`, `apres_*`, `reseau_port2000_30s` et `_120s`. Vent de 25 nœuds d'Ouest, PM du Havre, capture à 60 s.
   - **La mer « avant » du port n'était pas celle du large.** Elle était plate et vaseuse : la grille de 5 120 m mêle terre et estran. Le calme venait de cette grille, pas d'un abri.
   - Après : eau bleue à sa vraie profondeur.
   - Fetch et Hs au navire :

     | Lieu | Fetch | Hs |
     |---|---|---|
     | Bassin à l'Est (Eure) | 830 m | 0,19 m |
     | Port 2000 | 1 277 m | 0,23 m |
     | Avant-port | 60,5 km (moyenne cos² de rayons courts et « haute mer ») | 1,62 m (3,19 m au large) |

   - Clapot court dans les bassins. L'avant-port, ouvert à l'Ouest par la passe, reste agité.
   - Au large, rien ne change (teinte moyenne à 0,4 près). `essai` : abri et image identiques ; le fetch ne diffère que de 4 m, selon l'instant de la dérive.
3. **Temps et mémoire** (Forward+, PC partagé) :
   - Pièces lues sur ce PC : bloc prêt à 1,7 s ; mémoire statique +5 à 8 Mo ; vidéo +3 Mo.
   - **Réseau, cache vide** : index et 9 pièces (108,6 Ko) transférés. Bloc prêt à 49 s, derrière la file du décor ; mer du large avant, puis Hs 0,24 m. Aucune erreur, `.err` vides.
## Écarts connus (aucun cas particulier codé)
- Le fetch est compté comme la haute mer au-delà de 12,8 km. Une mer de 25 nœuds ne s'établit que vers 240 km de fetch (JONSWAP) : la baie de Seine est donc vue comme le large, comme les anciennes zones hors de leur masque.
- Hors du bloc, l'eau est profonde : la grille de 5 120 m n'est plus lue.
- L'abri du shader avance par pas de 187,5 m et peut sauter une digue de 25 m : c'est un budget, non retouché.
- Au pied des quais, la teinte sable déborde d'une maille. Canal et bassins de l'Est sont codés terre (voir le journal Pytheas).
- Les moutons suivent le vent, pas le fetch.
## Non fait ou non vérifié
- Index reçu avant la zone : relu, non joué.
- Passage d'une pièce à l'autre en route (sans hystérésis).
- Rendu compatibilité, nuit, autre PC, exécutables.
- Réalisme de l'agitation au port : il revient à ETDEL.
## Références
**Utilisés** : tâche `phileas_abri_mer.md` ; `CLAUDE.md` ; journaux `pytheas_abri_mer.md`, `phileas_monde_reseau.md` ; `PROTOCOLE_RESEAU.md` et exemples de `abri_mer` ; Phileas `passerelle_3d.gd`, `abri.gd`, `vagues.gdshaderinc`, `mer.gdshader`, `etat_mer.gd`, `client_pytheas.gd`, `paquet_zone.gd`, `poste.gd`, `verifier_protocole.gd`.
**Utiles** : scratchpad `phileas_abri\` (`run.ps1`, `essai.gd`, `scenarios.py`, `abri_*.toml`, `planche.py`, `phileas_ici.py`) ; Shore Protection Manual (1984), § 3-V.
