<!-- ETDEL © 2026 — notice : ajouter une zone ou un navire au simulateur, livré vide -->
# Ajouter une zone ou un navire

Pytheas est livré vide : ni zone, ni navire, ni scénario. Tout s'ajoute en posant un dossier à côté de `Pytheas.exe`, sans rien relancer : le poste instructeur voit le nouveau dossier en quelques secondes.

```text
Pytheas\
  Pytheas.exe
  monde\<nom de la zone>\zone.toml, paquet\
  navires\<nom du navire>\navire.toml
  enregistrements\scenarios\   vos exercices, enregistrés au poste instructeur
```

Le nom d'une zone ou d'un navire est celui de son dossier : lettres minuscules sans accent, chiffres et `_`.

## Récupérer une zone ou un navire
Copier le dossier entier depuis un autre PC, sans le renommer. Une mise à jour de Pytheas ne touche ni `monde\`, ni `navires\`, ni `enregistrements\`.

## Ajouter un navire
1. Créer `navires\<nom>\`.
2. Partir d'un `navire.toml` existant et le modifier. Marquer `# ESTIME` toute valeur sans source.
3. Vérifier au banc d'essais, depuis le dépôt :

```bash
python -m pytheas.banc_essais --navire <nom> --rapport
```

Une fiche de manœuvre s'obtient avec `Pytheas.exe banc_essais --fiches --navire <nom> --sortie fiches` (sans `--navire` : tous), pour tout navire qui a les sections d'un navire joué : `[machine.dynamique]`, `[transmetteur]`, `[[helices]]`, `[[safrans]]`, `[postes_de_vue]` et `[silhouette]`. Ce que le simulateur ne calcule pas (notes, navire estimé dans son ensemble) va dans sa section `[fiche]`. Le profil et la vue de dessus de la fiche viennent de `vue_profil.png`, `vue_dessus.png` et `vues.json` du dossier du navire, écrits depuis le dépôt par `godot --path ../Phileas res://navires3d/vitrine.tscn -- --vues --navire <nom>` ; sans eux, une silhouette simple.

## Ajouter une zone
Les zones sont produites à part, par le projet Monde. Une zone validée se livre en un dossier : copier `monde\<nom>\`, `paquet\` compris, dans le dossier `monde\` à côté de `Pytheas.exe`. Une zone peut aussi s'écrire entièrement à la main, sans paquet (format au début de `pytheas/commun/bibliotheque.py`).

Une nouvelle construction retire de `monde\` les zones que le dépôt n'a pas. Une zone fictive (`synthetique = true` dans `zone.toml`, comme `essai`, celle du banc d'essais) n'est pas proposée au poste instructeur.

Les paquets et les données tierces ne se versionnent ni ne se publient jamais.

## Consoles de la timonerie
La construction pose `modeles_tiers\passerelles\<nom>\console.glb` et `source.toml` à côté de `Pytheas.exe` ; la licence est dans `source.toml`, jamais diffusée hors du cercle d'ETDEL.

## Licences
Une ressource à usage non commercial (modèle, texture, donnée) se marque d'un commentaire `# LICENCE NC : <source>` dans le `navire.toml` ou le `zone.toml` qui l'utilise.

## Ancienne disposition
`bibliotheque\zones` et `bibliotheque\navires` restent lus si le nom n'est pas trouvé dans `monde\` ou `navires\`.

## Références
### Documents utilisés
- `pytheas/commun/bibliotheque.py` : formats `zone.toml`, `navire.toml`, `scenario.toml` et résolution des noms.

### Documents utiles
- `installation/NOTICE_OPENCPN.md` (dépôt) : cartes S-57 d'une zone dans OpenCPN.
