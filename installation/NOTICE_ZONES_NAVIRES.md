<!-- ETDEL © 2026 — notice : ajouter une zone ou un navire au simulateur, livré vide -->
# Ajouter une zone ou un navire

Pytheas est livré vide : ni zone, ni navire, ni scénario. Tout s'ajoute en posant un dossier à côté de `Pytheas.exe`, sans rien relancer : le poste instructeur voit le nouveau dossier en quelques secondes.

```text
Pytheas\
  Pytheas.exe
  zones\<nom de la zone>\zone.toml, paquet\
  navires\<nom du navire>\navire.toml
  enregistrements\scenarios\   vos exercices, enregistrés au poste instructeur
```

Le nom d'une zone ou d'un navire est celui de son dossier : lettres minuscules sans accent, chiffres et `_`.

## Récupérer une zone ou un navire
Copier le dossier entier depuis un autre PC, sans le renommer. Une mise à jour de Pytheas ne touche ni `zones\`, ni `navires\`, ni `enregistrements\`.

## Ajouter un navire
1. Créer `navires\<nom>\`.
2. Partir d'un `navire.toml` existant et le modifier. Marquer `# ESTIME` toute valeur sans source.
3. Vérifier au banc d'essais, depuis le dépôt :

```bash
python -m pytheas.banc_essais --navire <nom> --rapport
```

Une fiche de manœuvre s'obtient avec `Pytheas.exe banc_essais --fiches --navire <nom> --sortie fiches` (sans `--navire` : tous), pour tout navire qui a les sections d'un navire joué : `[machine.dynamique]`, `[transmetteur]`, `[[helices]]`, `[[safrans]]`, `[postes_de_vue]` et `[silhouette]`. Ce que le simulateur ne calcule pas (notes, navire estimé dans son ensemble) va dans sa section `[fiche]`. Le profil et la vue de dessus de la fiche viennent de `vue_profil.png`, `vue_dessus.png` et `vues.json` du dossier du navire, écrits depuis le dépôt par `godot --path phileas res://navires3d/vitrine.tscn -- --vues --navire <nom>` ; sans eux, une silhouette simple.

## Créer une zone
L'atelier de zones demande Python et ses bibliothèques : il n'est pas dans `Pytheas.exe` et se lance depuis le dépôt.

1. Créer `zones\<nom>\zone.toml` : emprise, sources et réglages, en partant d'une zone existante. Une zone peut aussi s'écrire entièrement à la main, sans paquet (format au début de `pytheas/commun/bibliotheque.py`).
2. Construire le paquet, une fois pour toutes :

```bash
python -m pytheas.outils.construire_zone --zone <nom>
```

3. Copier `zones\<nom>\`, `paquet\` compris, à côté de `Pytheas.exe`.

Les paquets et les données tierces ne se versionnent ni ne se publient jamais.

## Licences
Une ressource à usage non commercial (modèle, texture, donnée) se marque d'un commentaire `# LICENCE NC : <source>` dans le `navire.toml` ou le `zone.toml` qui l'utilise.

## Ancienne disposition
`bibliotheque\zones` et `bibliotheque\navires` restent lus si le nom n'est pas trouvé dans `zones\` ou `navires\`.

## Références
### Documents utilisés
- `pytheas/commun/bibliotheque.py` : formats `zone.toml`, `navire.toml`, `scenario.toml` et résolution des noms.
- `pytheas/outils/construire_zone.py` : atelier de zones.

### Documents utiles
- `docs/30_ZONES.md`, `docs/40_NAVIRES_TRAFIC_SCENARIOS.md` (dépôt).
- `installation/NOTICE_OPENCPN.md` (dépôt) : cartes S-57 d'une zone dans OpenCPN.
