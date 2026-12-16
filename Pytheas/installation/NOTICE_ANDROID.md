<!-- ETDEL © 2026 — notice : Phileas Instruments sur tablette et téléphone Android (installation, connexion, mise à jour) -->
# Phileas Instruments sur Android (tablette et téléphone)

Sur Android, seule l'application **Phileas Instruments** est proposée : conning, onglets d'instruments (gyro,
compas, clinomètre) et appareils (GPS, loch, sondeur, anémomètre, AIS, pilote), feux, signaux et onglet Vue. La vue 3D (Phileas Vue)
n'existe pas sur Android : elle reste sur les PC de la cabine. L'appareil est une fenêtre d'instruments de la cabine
comme une autre : il se connecte au serveur de l'instructeur par le Wi-Fi et ne montre que ce que montrent les
instruments en service du navire.

Fichier à installer : `Phileas-Instruments.apk` (dossier `_SIMU_ESSAI\Phileas-Android\` de la construction, une trentaine de
Mo). Appareils : Android 7.0 ou plus récent, processeur 64 bits (arm64, tous les appareils récents), OpenGL ES 3.0.

Les noms des menus d'Android changent un peu d'un fabricant et d'une version à l'autre (Samsung, Xiaomi, Pixel…) :
chercher le mot indiqué dans la recherche des Paramètres si le chemin n'est pas exactement le même.

## 1. Copier l'APK sur l'appareil

Au choix :

**a) Par le câble USB** (le plus simple)
1. Brancher la tablette ou le téléphone au PC par son câble USB, appareil déverrouillé.
2. Sur l'appareil, dans la notification « Recharge de cet appareil via USB », choisir **Transfert de fichiers**.
3. Sur le PC, l'appareil apparaît dans l'Explorateur : copier `Phileas-Instruments.apk` dans son dossier
   **Download** (Téléchargements).

**b) Par `adb` depuis le PC** (si les *platform-tools* d'Android sont installés sur le PC ; installe directement,
sans passer par l'étape 2)
1. Sur l'appareil : Paramètres → À propos du téléphone (ou de la tablette) → Informations sur le logiciel → toucher
   **7 fois** « Numéro de version » ; un message annonce les options pour les développeurs.
2. Paramètres → Options pour les développeurs → activer **Débogage USB**.
3. Brancher le câble, accepter sur l'appareil « Autoriser le débogage USB » pour ce PC.
4. Sur le PC, dans le dossier de l'APK :
   ```
   <dossier des platform-tools>\adb devices
   <dossier des platform-tools>\adb install -r Phileas-Instruments.apk
   ```
   `adb devices` doit lister l'appareil (« device ») ; `adb install` répond « Success ». Passer à l'étape 3.

## 2. Autoriser l'installation et installer

L'APK ne vient pas du Play Store : Android demande d'autoriser, une fois, l'application qui ouvre le fichier.
1. Ouvrir l'application **Fichiers** (ou **Mes fichiers** sur Samsung) → Téléchargements → toucher
   `Phileas-Instruments.apk`.
2. Android répond que l'installation d'applications inconnues est bloquée : toucher **Paramètres**, activer
   **Autoriser à partir de cette source** (Paramètres → Applications → Accès spécial des applications → Installation
   d'applications inconnues → Fichiers), puis revenir.
3. Toucher **Installer**. Si Play Protect avertit d'une application inconnue (l'APK est signé par une clé de
   débogage, pas par un éditeur du Play Store) : **Plus de détails** → **Installer quand même**. Ne pas l'envoyer à
   l'analyse si on ne le souhaite pas.
4. L'icône **Phileas Instruments** apparaît parmi les applications.

On peut ensuite retirer l'autorisation de la source (même réglage, désactivé) : elle ne sert qu'à installer.

## 3. Première connexion

1. **Même réseau Wi-Fi** que le PC du serveur (pas de réseau « invité » isolé, pas les données mobiles). Le serveur
   doit écouter sur le réseau : c'est le cas quand il est lancé par `Pytheas.exe` ; le pare-feu de son PC doit
   laisser passer ses ports TCP et UDP (47300 et 47301 par défaut).
2. Relever l'adresse affichée au **poste instructeur** (et dans la console du serveur) :
   « **Cabines : 192.168.x.y — port N** ». `127.0.0.1` ne convient pas : c'est l'appareil lui-même.
3. Lancer **Phileas Instruments**. Écran d'accueil :
   - **adresse** du serveur (192.168.x.y) et **port** (N), puis **Se connecter** ;
   - **navire** : un de ceux que l'instructeur a attribués aux cabines ;
   - **rôle de cette fenêtre** : `conduite` (onglet Conduite ; conduit, si l'appareil prend la COMMANDE), `conning`
     complet (tous les onglets), ou n'importe quels onglets cochés (conduite, NAVIPILOT, FE-700, GP-170, RD-33,
     feux…) ;
   - **Embarquer**.
   Ou bien (0.17.0) **Écran de cabine** après l'adresse : l'appareil affiche son grand numéro et attend que
   l'instructeur l'installe dans une cabine au configurateur du poste instructeur (onglet Cabines : place, nom,
   onglets) ; à la séance suivante, relancé, il reprend sa place de lui-même. Pour en sortir : **Changer de rôle**, sous
   le grand numéro.
4. L'écran garde l'orientation de l'appareil (portrait ou paysage, selon la rotation automatique d'Android) ; en
   portrait, les onglets se rangent en colonne. On **glisse du doigt** pour faire défiler la barre des onglets et le
   contenu d'un onglet plus long que l'écran ; un appui bref choisit ou presse. Le bouton **COMMANDE** prend la
   conduite du navire (un seul poste aux commandes par navire).
5. Si le serveur s'arrête puis redémarre, l'application se reconnecte d'elle-même.

## 4. Pendant l'exercice

- **L'écran ne se met pas en veille** tant que Phileas Instruments est au premier plan (réglage de l'application).
  Brancher l'appareil sur son chargeur pour un exercice long.
- Passée en arrière-plan (autre application, écran éteint à la main), l'application est suspendue par Android et se
  reconnecte d'elle-même à son retour au premier plan, en moins de 10 s ; reprendre alors la COMMANDE si on l'avait.
- **Économie d'énergie** : seulement en cas de problème (coupures répétées, application relancée depuis le début à
  son retour, Wi-Fi coupé écran éteint) : Paramètres → Applications → Phileas Instruments → Batterie →
  **Sans restriction** (ou « Non optimisée ») ; Paramètres → Wi-Fi → avancés : Wi-Fi toujours actif en veille, si
  l'appareil le propose. Sinon, ne rien changer.
- Le son (buzzer des alarmes, signaux sonores) sort du haut-parleur de l'appareil ; régler son volume « multimédia ».

## 5. Mise à jour

Installer le nouvel `Phileas-Instruments.apk` par-dessus l'ancien (étapes 1 et 2, ou `adb install -r`) : les réglages
de l'application (onglet ouvert, réglages du sondeur, son) sont gardés. Si Android refuse la mise à jour
(« conflit avec un package existant » : APK construit sur un autre PC, avec une autre clé de débogage), désinstaller
d'abord l'ancienne application (§ 6), puis installer.

## 6. Désinstallation

Appui long sur l'icône **Phileas Instruments** → **Désinstaller** (ou Paramètres → Applications → Phileas
Instruments → Désinstaller ; par `adb` : `adb uninstall fr.etdel.phileas.instruments`).

## 7. Construction de l'APK (PC de construction)

`installation\construire.bat` produit l'APK (étape facultative) quand le PC de construction a :
- Godot 4.7.2 et ses **modèles d'export**, dont `android_debug.apk` (`installation\installer_godot.bat modeles`) ;
- un **JDK 17** (par exemple Eclipse Temurin 17) ;
- le **SDK Android** : *platform-tools*, *build-tools* (35.x) et une *platform* (android-35), licences acceptées
  (`sdkmanager --licenses`) ;
- les chemins du JDK et du SDK dans les réglages de l'éditeur de Godot (Éditeur → Paramètres de l'éditeur → Export →
  Android : *Java SDK Path*, *Android SDK Path*), ou les variables d'environnement `JAVA_HOME` et `ANDROID_HOME` ;
- la **clé de débogage** (`%APPDATA%\Godot\keystores\debug.keystore`, créée par l'éditeur de Godot une fois les
  chemins réglés ; ou à la main :
  `keytool -genkeypair -keystore debug.keystore -alias androiddebugkey -storepass android -keypass android
  -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Android Debug,O=Android,C=US"`), réglée dans *Debug Keystore*.

Sans l'un d'eux, la construction continue sans l'APK et son bilan dit ce qui manque ; `construire.ps1 -SansAndroid`
s'en passe. Paquet : `fr.etdel.phileas.instruments` ; APK de débogage (non publié sur le Play Store).

## Références

### Documents utilisés
- Android Developers — *Install apps from unknown sources* et *Configure on-device developer options*.
  https://developer.android.com/studio/debug/dev-options
- Android Developers — *Android Debug Bridge (adb)*. https://developer.android.com/tools/adb
- Godot Engine 4.7 — *Exporting for Android* (modèles d'export, JDK, SDK, clé de débogage, variables
  `GODOT_ANDROID_KEYSTORE_DEBUG_*`). https://docs.godotengine.org/en/4.7/tutorials/export/exporting_for_android.html
- Pytheas — `installation/export_presets.modele.cfg` (préréglage « Phileas Android ») et `installation/construire.ps1`.

### Documents utiles
- Android Developers — *Support different pixel densities* (dp, densité). https://developer.android.com/training/multiscreen/screendensities
- Android Developers — *Optimize for Doze and App Standby* (économie d'énergie).
  https://developer.android.com/training/monitoring-device-state/doze-standby
- Pytheas — `installation/LISEZMOI_PHILEAS.txt` (rôles des fenêtres, options) et `README.md`.
