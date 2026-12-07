<!-- ETDEL © 2026 — organisation du dossier du simulateur -->
# Simulateur : ce qu'il y a dans `_SIMU`

| Dossier | Contenu |
|---|---|
| `Pytheas` | **Le serveur de simulation** (Python), dépôt git. Seulement ce qui est validé et exploitable : le code, `monde\` (zones validées, aujourd'hui la zone d'essai), `navires\` (navires et leurs modèles 3D validés), `modeles_tiers\` (consoles de passerelle, fichiers reçus des navires avec leur source), enregistrements et captures |
| `Phileas` | **Le poste de conduite** (Godot), dépôt git à part. Il affiche ce que le serveur calcule et cherche les modèles 3D dans `Pytheas` |
| `Monde` | **La production du monde** S-57 et 3D, selon la procédure (`docs\30_monde.md`). `sources\` : téléchargements, maquettes des ports d'ETDEL, cartes SHOM, ancienne bibliothèque 3D et relevés d'amers (matière première, jamais versionnée). Une zone validée entre dans `Pytheas\monde\` |
| `Gnomon` | Le pupitre matériel, dépôt git à part |
| `docs` | **Les consignes et décisions**, communes à tous les projets : un document par domaine, notes de source, références visuelles |
| `chantiers` | Copies de travail **temporaires**, voir ci-dessous. Vide quand aucun travail parallèle n'est en cours |
| `outils` | Logiciels : Blender, JDK et SDK Android (pour construire Phileas sur Android) |

Le dossier d'essai, le simulateur compilé qu'on lance pour essayer et simuler, est `D:\CLAUDE_CODE\_SIMU_ESSAI`, à côté de `_SIMU` (sous-dossiers `Pytheas`, `Phileas`). Il se reconstruit depuis `Pytheas` (`installation\construire.bat`) à chaque jalon clos.

## Les chantiers, en clair

Un chantier, c'est une deuxième copie du code d'un dépôt, sur sa propre branche, pour que deux agents modifient le code en même temps sans se gêner. Rien de lourd n'y est recopié : les paquets, modèles et enregistrements restent dans `Pytheas`.

1. **On ouvre** une session dans le dossier du chantier. Pour un nouveau sujet : `nouveau_chantier.bat <nom>` (dépôt Pytheas).
2. **On travaille** : le code change seulement dans ce chantier.
3. **Quand c'est fini**, on fusionne le chantier dans `main`, vérifié au banc d'essais et par un lancement réel, à la demande d'ETDEL.
4. **On retire le chantier** (`python chantier.py retirer <nom>`) : le dossier disparaît. Ne jamais le supprimer à la main.

**À éviter** : deux agents dans le même dossier, et deux agents sur les mêmes fichiers.

## Références
### Documents utilisés
- `docs\90_organisation.md` : organisation, agents, chantiers, feuille de route.
- `chantier.py` : création et retrait des chantiers.

### Documents utiles
- `docs\30_monde.md` : procédure de production du monde.
- `CLAUDE.md` : règles du projet.
