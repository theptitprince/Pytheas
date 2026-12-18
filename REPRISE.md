<!-- ETDEL © 2026 — reprise du travail sur un ordinateur neuf -->
# Reprise sur un ordinateur neuf

But : repartir d'un clone de GitHub (`theptitprince/Pytheas`, privé) et du dossier de sauvegarde des sources du monde, sans rien d'autre. Chaque étape se termine par une vérification ; ne passer à la suivante que si elle est bonne. Commandes dans `cmd`, sauf mention.

Où en est le travail (reprise après une longue interruption, même ordinateur ou non) : `CLAUDE.md`, « Jalon en cours », puis `docs\90_organisation.md` § 15 (état, décisions d'ETDEL du 17/12/2026) ; ce qui reste dû est dans les « À faire » et « Questions ouvertes » des documents de `docs\`. Aucun calcul n'est laissé en cours entre deux périodes de travail. Un chantier reste ouvert au 19/12/2026 : `preparation_ports` (branche `chantier/preparation_ports`, non fusionnée ; à lire sur cette branche : `.claude\taches\journal\preparation_ports_nuit.md`, « État pour une reprise » et « À trancher par ETDEL »).

Emplacements attendus (les outils et la mémoire des sessions les supposent) :

| Dossier | Contenu |
|---|---|
| `D:\CLAUDE_CODE\_SIMU` | le dépôt (clone) |
| `D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU` | sources du monde (copie de la sauvegarde) |
| `D:\CLAUDE_CODE\_SIMU_ESSAI` | dossier d'essai, créé par la construction |

## 1. Logiciels de base
- Windows 11, 64 bits.
- **Git pour Windows** (git-scm.com). Vérification : `git --version`.
- **Python 64 bits** (python.org, cocher « Add python.exe to PATH ») : 3.13 ou plus récent pour `Pytheas` (`pyproject.toml`) ; **3.15** pour la production du monde (`monde_production\requirements.txt`, `machine_reference.toml` : 3.15.0). Installer 3.15 pour tout faire. Vérification : `py -3 --version`.
- **uv**, pour l'environnement de la production du monde (§ 11) : `pip install uv` (ou astral.sh/uv), sans compte. Vérification : `uv --version`.
- Windows PowerShell 5.1 (`powershell`) et `robocopy` : présents dans Windows, employés par l'installation et `construire.ps1`.

## 2. Cloner le dépôt
```
mkdir D:\CLAUDE_CODE
git clone https://github.com/theptitprince/Pytheas.git D:\CLAUDE_CODE\_SIMU
```
Le dépôt est privé : la connexion à GitHub se fait par le compte d'ETDEL. Vérification : `git -C D:\CLAUDE_CODE\_SIMU log -1 --oneline` affiche le dernier commit de `main`, et `D:\CLAUDE_CODE\_SIMU\Pytheas\monde\manche\monde.json` existe.

Pupitre matériel (facultatif, son propre dépôt) : `git clone https://github.com/theptitprince/Gnomon.git D:\CLAUDE_CODE\_SIMU\Gnomon`.

## 3. Reposer la sauvegarde des sources du monde
Copier le dossier de sauvegarde tel quel en `D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU` (à côté de `_SIMU`). Si le clone n'est pas dans `D:\CLAUDE_CODE`, le poser où l'on veut et définir `SIMU_SOURCES=<chemin>\_SAUVEGARDE_SOURCES_SIMU\sources_monde`. Son `LISEZMOI.md` dit ce qu'il contient, ce qui se retélécharge et ce qui ne se retrouve nulle part ailleurs (données d'ETDEL). Vérification : `dir D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\sources_monde`.

Sans ce dossier, le simulateur marche (le monde produit `manche` est dans le dépôt) ; seule la production du monde est impossible.

## 4. Environnement Python et Godot
```
cd /d D:\CLAUDE_CODE\_SIMU\Pytheas
installation\installer_dependances.bat modeles
```
Crée `Pytheas\.venv`, installe le paquet `pytheas` en mode éditable (extras serveur, outils, banc, dev, construction), puis, par `installer_godot.ps1`, Godot 4.7.2 (version figée, empreinte SHA-512 vérifiée) dans `%LOCALAPPDATA%\Programs\Godot`, la commande `godot` (ajoutée au PATH de l'utilisateur), la variable d'utilisateur `GODOT_PYTHEAS` et, avec `modeles`, les modèles d'export (environ 1 Go). Ouvrir ensuite une **nouvelle** console (PATH mis à jour).

Le script attend une touche à la fin ; l'argument `sans_pause` l'évite (appel depuis un autre script). L'argument `a_blanc` affiche ce qui serait fait sans rien installer. Les arguments se combinent.

Vérification :
```
cd /d D:\CLAUDE_CODE\_SIMU\Pytheas
.venv\Scripts\python.exe -m pytheas --version
godot --version
```
attendu : `Pytheas <version>` et `4.7.2.stable…`.

## 5. Première importation du projet Godot
```
cd /d D:\CLAUDE_CODE\_SIMU\Pytheas
godot --headless --path ..\Phileas --import
```
Vérification : `echo %errorlevel%` rend 0 et le dossier `D:\CLAUDE_CODE\_SIMU\Phileas\.godot` existe.

## 6. Configuration locale du poste (facultatif)
```
cd /d D:\CLAUDE_CODE\_SIMU\Pytheas
copy config_locale.exemple.toml config_locale.toml
```
Sans ce fichier, les valeurs par défaut s'appliquent. Il n'est jamais versionné.

## 7. Mémoire des sessions
La mémoire des sessions est versionnée en copie dans `.claude\memoire\`. La reposer dans le dossier de mémoire de l'outil, puis y relier le dossier de projet de `_SIMU` :
```
mkdir "%USERPROFILE%\.claude\projects\D--CLAUDE-CODE\memory"
xcopy /E /I /Y D:\CLAUDE_CODE\_SIMU\.claude\memoire "%USERPROFILE%\.claude\projects\D--CLAUDE-CODE\memory"
mkdir "%USERPROFILE%\.claude\projects\D--CLAUDE-CODE--SIMU"
mklink /J "%USERPROFILE%\.claude\projects\D--CLAUDE-CODE--SIMU\memory" "%USERPROFILE%\.claude\projects\D--CLAUDE-CODE\memory"
```
Vérification : `type "%USERPROFILE%\.claude\projects\D--CLAUDE-CODE--SIMU\memory\MEMORY.md"` affiche l'index. Les chantiers créés ensuite par `nouveau_chantier.bat` reçoivent le même lien.

## 8. Outils dans `_SIMU\outils` (non versionnés)
Versions relevées sur le poste de développement le 07/12/2026 (Blender : figé par `machine_reference.toml`) :

| Outil | Version | Place | Sert à |
|---|---|---|---|
| Blender | 5.1.2 (archive portable Windows x64, blender.org) | `outils\blender\blender-5.1.2-windows-x64\blender.exe` | production 3D du monde (`monde_production\outils\monde_3d`) |
| JDK | 17, Eclipse Temurin 17.0.20.1+1 | `outils\jdk-17.0.20.1+1` | export Android de Phileas |
| SDK Android | cmdline-tools, platform-tools, build-tools 35.0.1, platform android-35, licences acceptées (`sdkmanager --licenses`) | `outils\android-sdk` | export Android de Phileas |
| Mayara | mayara-server 3.17.6 (Apache-2.0, `github.com/MarineYachtRadar/mayara-server`, release v3.17.6, fichier `mayara-server-v3.17.6-x86_64-pc-windows.zip`) | `outils\mayara` | afficheur de radar de comparaison (`docs\20_instruments.md`) |

Pour l'Android, donner ensuite à Godot les chemins du JDK et du SDK (réglages de l'éditeur ou `JAVA_HOME` et `ANDROID_HOME`) : `Pytheas\installation\NOTICE_ANDROID.md`, construction de l'APK. Sans eux, la construction saute l'APK sans échouer.

Vérification : `D:\CLAUDE_CODE\_SIMU\outils\blender\blender-5.1.2-windows-x64\blender.exe --version` affiche `Blender 5.1.2` ; `D:\CLAUDE_CODE\_SIMU\outils\jdk-17.0.20.1+1\bin\java.exe -version` affiche 17.

## 9. Tests
```
cd /d D:\CLAUDE_CODE\_SIMU\Pytheas
.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider -rfEs tests
```
Durée : environ 2 h 45 pour la suite entière sur une machine au repos (mesuré les 17 et 18/12/2026 ; près de 4 h si d'autres travaux tournent), le banc d'essais étant le plus long. Dernier passage, le 18/12/2026 : 2977 passés, 1 sauté, 13 échecs attendus. Attendu sur un clone neuf : aucun échec ; sautés attendus : 1 (`tests\hydro\test_quai_monde.py` : session d'ETDEL absente, enregistrements jamais versionnés) et 1 (`tests\noyau\test_monde_carte_radar.py` : zone `essai_monde` absente). Tout autre sauté est à expliquer (`-rs` donne le motif).

Démarrage du serveur, quelques secondes, sans écran :
```
.venv\Scripts\python.exe -m pytheas.serveur --scenario pytheas\banc_essais\scenarios\manche_ferry_215_maquette.toml --duree 5 --sans-journaux --sans-nmea
.venv\Scripts\python.exe -m pytheas.serveur --scenario pytheas\banc_essais\scenarios\essai_ferry_215_petits_fonds.toml --zone essai --duree 5 --sans-journaux --sans-nmea
```
attendu : `Monde « manche » : version …` puis `PRET`, arrêt au bout de 5 s, code de sortie 0 ; de même sur la zone `essai`.

## 10. Construire le dossier d'essai
```
cd /d D:\CLAUDE_CODE\_SIMU\Pytheas
installation\construire.bat
```
Résultat : `D:\CLAUDE_CODE\_SIMU_ESSAI\Pytheas` (Pytheas.exe, Pytheas-Instructeur.exe, monde, navires, scénarios) et `D:\CLAUDE_CODE\_SIMU_ESSAI\Phileas` (cabines), plus `Phileas-Android` : l'APK n'est produit que si le SDK Android (avec ses build-tools), le JDK 17, le modèle d'export Android et la clé de débogage sont trouvés, par les réglages de l'éditeur Godot (`export/android/...`) ou par `JAVA_HOME` et `ANDROID_HOME` ; sinon l'étape est sautée, le bilan dit ce qui manque et la construction réussit (`-SansAndroid` pour s'en passer). Vérification : le bilan final, et `D:\CLAUDE_CODE\_SIMU_ESSAI\Pytheas\Pytheas.exe --version`.

## 11. Refaire le monde (production)
Seulement pour produire ou modifier le monde ; le monde produit est déjà dans le dépôt (`Pytheas\monde\manche`).
1. Sources : l'étape 3, et le `LISEZMOI.md` du dossier de sauvegarde.
2. Environnement Python de la production, `Pytheas\monde_production\.venv` : la commande exacte est en tête de `Pytheas\monde_production\requirements.txt`.
3. Blender : l'étape 8.
4. Procédure et commandes de la chaîne : `docs\30_monde.md`.

Vérification, depuis `Pytheas\monde_production` : `.venv\Scripts\python.exe -m outils.monde_socle.verifier_geo` (module géo contre PROJ, rapide), puis `.venv\Scripts\python.exe -m outils.monde_socle.registre` (hache toute la sauvegarde, environ une minute ; réécrit `sources\registre.csv`, qui ne doit pas changer).

## Références
### Documents utilisés
- `LISEZMOI.md` : arborescence du dépôt et chantiers.
- `Pytheas\installation\installer_dependances.bat`, `installer_godot.ps1`, `construire.ps1` : installation et construction.
- `Pytheas\installation\NOTICE_ANDROID.md` : outils de l'export Android.
- `Pytheas\monde_production\config\machine_reference.toml` : versions figées de Python, Blender et Godot.
- `Pytheas\monde_production\requirements.txt` : environnement de la production du monde.
- `outils\mayara\source.toml` (poste de développement) : source de Mayara.

### Documents utiles
- `D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\LISEZMOI.md` : contenu de la sauvegarde des sources.
- `docs\00_cadre.md`, `docs\90_organisation.md` : cadre et organisation.
- `docs\30_monde.md` : procédure de production du monde.
