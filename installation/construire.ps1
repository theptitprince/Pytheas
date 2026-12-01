# ETDEL © 2026 — construction en deux dossiers : _SIMU_ESSAI\Pytheas (serveur, instructeur) et _SIMU_ESSAI\Phileas (cabines)
#
# Lancé par construire.bat (double-clic), ou directement, depuis n'importe quel dossier :
#   powershell -NoProfile -ExecutionPolicy Bypass -File installation\construire.ps1 [-SansAndroid]
#
# Résultat en deux dossiers (ignorés par git), chacun autonome et copiable tel quel sur un autre PC (J6a, demande
# d'ETDEL du 28/10/2026) :
# _SIMU_ESSAI\Pytheas\ : le serveur et le poste instructeur (PC de l'instructeur)
#   Pytheas.exe                  lanceur (serveur et poste instructeur), serveur, banc d'essais et rejeu (mêmes
#                                sous-commandes que python -m pytheas) ; Pytheas.exe sans argument démarre le serveur
#                                en préparation, qui ouvre le poste instructeur
#   Pytheas-Instructeur.exe      poste instructeur exporté par Godot (même projet que Phileas, préréglage
#                                « Pytheas Instructeur », scène instructeur/instructeur.tscn), ouvert par le serveur
#   _internal\                   Python et les bibliothèques (PyInstaller, mode onedir)
#   monde\, navires\             un dossier par zone et par navire (0.24.0, NOTICE_ZONES_NAVIRES.md) ;
#                                toutes les zones de monde\ du dépôt de construction copiées, chacune en miroir (carte\ sans purge) ;
#                                depuis un chantier, une zone absente est prise dans Pytheas\monde du dossier principal ;
#                                navires\ copié de navires\ du dépôt de construction, sans miroir (depuis un chantier,
#                                les fichiers ignorés par git sont pris dans Pytheas\navires du dossier principal)
#   bibliotheque\                exemples de cabines
#   config_locale.exemple.toml   à copier en config_locale.toml pour régler ce poste
# _SIMU_ESSAI\Phileas\ : les cabines élèves seules (0.16.0 : deux applications du même projet Godot ; plusieurs PC par cabine,
# ou le même PC) :
#   Phileas-Vue.exe              vue 3D (préréglage « Windows Desktop », fonction « vue ») : rôles vue3d et vue_conning
#                                (vue 3D et bande d'instruments sur un écran), et la tout-en-un, outil d'essai ; plein
#                                écran d'office, lançable plusieurs fois sur plusieurs PC
#   Phileas-Instruments.exe      conning, onglets, instruments et ECDIS provisoire, sans aucune 3D (préréglage « Phileas
#                                Instruments », fonction « instruments »)
#                                Les deux : écran d'accueil (adresse du serveur, navire, rôle de la fenêtre) ou options
#                                --serveur, --navire, --role, --poste, --numero
#   LISEZMOI.txt                 lancement et options des cabines
#   ecran_cabine.bat             (0.17.0) modèle : une fenêtre Phileas par écran du PC, en écran de cabine
# _SIMU_ESSAI\Phileas-Android\ (0.17.0, J9b, facultatif) : Phileas Instruments pour tablette et téléphone Android (jamais la
# vue du monde sur Android, consigne d'ETDEL) :
#   Phileas-Instruments.apk      APK de débogage signé avec la clé de débogage de Godot (préréglage « Phileas Android »)
#   NOTICE_ANDROID.md            installation sur l'appareil, première connexion, mise à jour
# 0.16.0 : plus de Phileas.exe (la cabine d'essai du lanceur, --cabine, est la tout-en-un de Phileas-Vue.exe) ; un
# Phileas.exe d'une construction antérieure disparaît avec l'ancien dossier _SIMU_ESSAI\Phileas.
# Les deux exportations Godot demandent ses modèles d'export de la même version ; sans eux, seul _SIMU_ESSAI\Pytheas\ est
# construit, sans son poste instructeur (le bilan dit comment y remédier).
# PyInstaller recrée _SIMU_ESSAI\Pytheas\ à chaque construction ; un config_locale.toml et un dossier enregistrements\
# (rapports du banc d'essais de Pytheas.exe) qu'on y a posés sont gardés.
#
# Étapes :
#   1. contrôle de .venv et de PyInstaller (sinon : installation\installer_dependances.bat) ;
#   2. PyInstaller : onedir, console, nom Pytheas, point d'entrée installation\pytheas_exe.py,
#      --collect-submodules pytheas (les modules physiques sont chargés par importlib, invisibles à l'analyse
#      des imports), fichiers de travail dans build\ ;
#   3. copie de la bibliothèque et du modèle de configuration locale à côté de l'exécutable ;
#   4. contrôle : _SIMU_ESSAI\Pytheas\Pytheas.exe --version ;
#   5. export du poste instructeur et de la cabine, si Godot et ses modèles d'export de la même version sont
#      installés : Godot est cherché comme le fait le lanceur ([chemins] godot de config_locale.toml, variable
#      GODOT_PYTHEAS, « godot » du PATH) ; installation\export_presets.modele.cfg est copié en
#      ..\Phileas\export_presets.cfg, puis godot --headless --path ..\Phileas --import (première importation des
#      ressources), puis godot --headless --path ..\Phileas --export-debug "Pytheas Instructeur"
#      _SIMU_ESSAI\Pytheas\Pytheas-Instructeur.exe, --export-debug "Windows Desktop" _SIMU_ESSAI\Phileas\Phileas-Vue.exe et
#      --export-debug "Phileas Instruments" _SIMU_ESSAI\Phileas\Phileas-Instruments.exe (_SIMU_ESSAI\Phileas\ vidé avant).
#      Export de débogage, pas de publication : seul le modèle de débogage signale les erreurs de script GDScript
#      (SCRIPT ERROR et pile d'appels sur la sortie d'erreur, donc dans poste.log par le lanceur, et dans
#      user://logs/godot.log) et interrompt la fonction fautive ; le modèle de publication les tait toutes et
#      continue en silence (vérifié sur Godot 4.7.2 avec une erreur volontaire, revue de la fin de J1b). Toujours
#      sans console (préréglage : debug/export_console_wrapper=0).
#      Sans Godot ou sans ses modèles d'export, les cabines ne sont pas construites et le bilan dit comment y remédier.
#   5 bis. (0.17.0, J9b, facultatif ; -SansAndroid pour s'en passer) APK Android de Phileas Instruments, seulement si
#      le modèle d'export Android de la même version de Godot (android_debug.apk), un JDK 17 (bin\java.exe), un SDK
#      Android (build-tools\<version>\apksigner.bat) et la clé de débogage sont trouvés : réglages de l'éditeur de Godot
#      (%APPDATA%\Godot\editor_settings-<X.Y>.tres : export/android/java_sdk_path, android_sdk_path, debug_keystore),
#      sinon variables d'environnement JAVA_HOME, ANDROID_HOME ou ANDROID_SDK_ROOT, GODOT_ANDROID_KEYSTORE_DEBUG_PATH
#      (clé par défaut : %APPDATA%\Godot\keystores\debug.keystore). Godot lit ses réglages, et à défaut ces
#      variables. Puis godot --headless --path ..\Phileas --export-debug "Phileas Android"
#      _SIMU_ESSAI\Phileas-Android\Phileas-Instruments.apk (_SIMU_ESSAI\Phileas-Android\ vidé avant), et la notice à côté. Outil
#      manquant : l'étape est sautée, le bilan dit ce qui manque et la construction continue, sans échec.
#
# Code de sortie : 0 si Pytheas.exe est construit et que les deux cabines le
# sont aussi, ou que leur absence est expliquée (Godot ou modèles d'export absents), de même pour l'APK Android (sauf
# -SansAndroid ; outils Android absents : expliqué, pas d'échec) ; 1 en cas d'échec.
# Fichier en UTF-8 avec BOM : Windows PowerShell 5.1 lirait sinon mal les accents.

param([switch]$SansAndroid)

$ErrorActionPreference = 'Stop'

$racine = Split-Path -Parent $PSScriptRoot
$python = Join-Path $racine '.venv\Scripts\python.exe'
$build = Join-Path $racine 'build'
# Projet Phileas : dépôt voisin ; depuis un chantier (_SIMU\chantiers\<nom>), celui de _SIMU, deux niveaux au-dessus.
$voisin = Split-Path $racine -Parent
$phileas = Join-Path $voisin 'Phileas'
$auDessus = Split-Path $voisin -Parent
if ($auDessus -and -not (Test-Path -LiteralPath (Join-Path $phileas 'project.godot')) -and
        (Test-Path -LiteralPath (Join-Path $auDessus 'Phileas\project.godot'))) {
    $phileas = Join-Path $auDessus 'Phileas'
}
# Dossier d'essai (règle d'ETDEL du 11/11/2026) : _SIMU_ESSAI, à côté du dossier qui contient Pytheas et Phileas
# (_SIMU). Depuis un chantier, la construction reste dans son dist\ : le dossier d'essai ne reçoit que le dépôt principal.
$dist = Join-Path $racine 'dist'
if ($auDessus -and $voisin -eq (Split-Path $phileas -Parent)) { $dist = Join-Path $auDessus '_SIMU_ESSAI' }
$sortie = Join-Path $dist 'Pytheas'
$pytheasExe = Join-Path $sortie 'Pytheas.exe'
$sortiePhileas = Join-Path $dist 'Phileas'
$phileasExe = Join-Path $sortiePhileas 'Phileas-Vue.exe'
$instrumentsExe = Join-Path $sortiePhileas 'Phileas-Instruments.exe'
$radarExe = Join-Path $sortiePhileas 'Phileas-Radar.exe'
$ecdisExe = Join-Path $sortiePhileas 'Phileas-ECDIS.exe'
$instructeurExe = Join-Path $sortie 'Pytheas-Instructeur.exe'
$sortieAndroid = Join-Path $dist 'Phileas-Android'
$apk = Join-Path $sortieAndroid 'Phileas-Instruments.apk'
$entree = Join-Path $PSScriptRoot 'pytheas_exe.py'
$modelePreset = Join-Path $PSScriptRoot 'export_presets.modele.cfg'
$aideDependances = 'installation\installer_dependances.bat'
$aideModeles = 'installation\installer_godot.bat modeles'
# Modèle d'export Windows de débogage (voir l'en-tête : erreurs de script signalées), dans le dossier des modèles de
# la version de Godot utilisée.
$modeleWindows = 'windows_debug_x86_64.exe'
# 0.17.0 (J9b) : modèle d'export Android de débogage (APK signé par la clé de débogage), même dossier.
$modeleAndroid = 'android_debug.apk'

function Executer([string]$programme, [string[]]$arguments) {
    # Lance un programme, affiche sa sortie et rend son code de sortie. ErrorActionPreference passe à Continue le
    # temps de l'appel : Windows PowerShell 5.1 peut changer chaque ligne écrite sur la sortie d'erreur d'un
    # programme en erreur PowerShell, fatale avec Stop.
    $precedente = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        & $programme @arguments | Out-Host
        return $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $precedente
    }
}

function LireLigne([string]$programme, [string[]]$arguments) {
    # Dernière ligne non vide écrite par un programme sur sa sortie standard ; $null s'il n'a rien écrit ou si son
    # code de sortie n'est pas nul. Sa sortie d'erreur s'affiche telle quelle.
    $precedente = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $lignes = @(& $programme @arguments | Where-Object { "$_".Trim() })
        if ($LASTEXITCODE -ne 0 -or $lignes.Count -eq 0) { return $null }
        return "$($lignes[-1])".Trim()
    } finally {
        $ErrorActionPreference = $precedente
    }
}

function PoserConsoles {
    # Consoles de la timonerie (modeles_tiers\passerelles\<nom> : console.glb et source.toml seulement) posees a cote de
    # Pytheas.exe, ou Phileas les cherche. Un fichier identique est laisse ; un different est remplace (produit de la chaine).
    # Rend le nombre de fichiers poses.
    $posees = 0
    $origine = Join-Path $racine 'modeles_tiers\passerelles'
    if (-not (Test-Path -LiteralPath $origine -PathType Container)) { return 0 }
    foreach ($dossier in Get-ChildItem -LiteralPath $origine -Directory) {
        foreach ($nom in 'console.glb', 'source.toml') {
            $source = Join-Path $dossier.FullName $nom
            if (-not (Test-Path -LiteralPath $source -PathType Leaf)) { continue }
            $cible = Join-Path $sortie "modeles_tiers\passerelles\$($dossier.Name)\$nom"
            if ((Test-Path -LiteralPath $cible -PathType Leaf) -and
                (Get-FileHash -LiteralPath $source).Hash -eq (Get-FileHash -LiteralPath $cible).Hash) { continue }
            New-Item -ItemType Directory -Force -Path (Split-Path -Parent $cible) | Out-Null
            Copy-Item -LiteralPath $source -Destination $cible -Force
            $posees++
        }
    }
    return $posees
}

function VersionPaquet([string]$zone) {
    # Version du paquet d'une zone, comme journaux.py edition_zone : paquet.json « version » (monde en pyramide), sinon
    # paquet\empreinte.toml « empreinte » (ancien format, 12 premiers caracteres) ; « sans paquet » sinon.
    try {
        $j = Get-Content -LiteralPath (Join-Path $zone 'paquet.json') -Raw -Encoding UTF8 | ConvertFrom-Json
        if ($j.version) { return "version $($j.version)" }
    } catch {}
    $toml = Join-Path $zone 'paquet\empreinte.toml'
    if (Test-Path -LiteralPath $toml -PathType Leaf) {
        $m = Select-String -LiteralPath $toml -Pattern '^\s*empreinte\s*=\s*"([^"]*)"' | Select-Object -First 1
        if ($m) { return "empreinte " + $m.Matches[0].Groups[1].Value.Substring(0, [Math]::Min(12, $m.Matches[0].Groups[1].Value.Length)) }
    }
    return 'sans paquet'
}

function CopierBibliotheque {
    # 0.24.0 : simulateur livré vide (ETDEL, 04/11/2026), remplacé pour le dossier d'essai garni : monde et navires livrés depuis
    # le 15 et le 22/11/2026, scénarios livrés depuis le 01/12/2026 (ETDEL). Copie les scénarios, les exemples de cabines et
    # le modèle de configuration locale, crée monde\ et navires\ avec leur mode d'emploi. Rend le résumé.
    $source = Join-Path $racine 'bibliotheque'
    $cible = Join-Path $sortie 'bibliotheque'
    # cabines\ est refait ; scenarios\ est copié sans rien effacer de ce qu'ETDEL y a mis
    if (Test-Path -LiteralPath (Join-Path $cible 'cabines')) { Remove-Item -LiteralPath (Join-Path $cible 'cabines') -Recurse -Force }
    New-Item -ItemType Directory -Force -Path (Join-Path $cible 'scenarios') | Out-Null
    foreach ($fichier in Get-ChildItem -LiteralPath (Join-Path $racine 'pytheas\banc_essais\scenarios') -Filter *.toml -File) {
        $dest = Join-Path $cible "scenarios\$($fichier.Name)"
        Copy-Item -LiteralPath $fichier.FullName -Destination $dest -Force
        Set-ItemProperty -LiteralPath $dest -Name IsReadOnly -Value $false   # les exe et ETDEL doivent pouvoir les remplacer
    }
    $origine = Join-Path $source 'cabines'
    if (-not (Test-Path -LiteralPath $origine -PathType Container)) {
        throw "Bibliotheque incomplete : dossier $origine absent."
    }
    Copy-Item -LiteralPath $origine -Destination $cible -Recurse -Force
    foreach ($dossier in 'monde', 'navires') {
        New-Item -ItemType Directory -Force -Path (Join-Path $sortie $dossier) | Out-Null
    }
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'NOTICE_ZONES_NAVIRES.md') -Destination $sortie -Force
    Copy-Item -LiteralPath (Join-Path $racine 'config_locale.exemple.toml') -Destination $sortie -Force
    # Navires : fiches, manifestes, modeles, vues copies depuis le depot de construction, sans miroir (rien d'efface dans
    # la cible). Depuis un chantier, ce que git n'y met pas (manifeste.json, modele_importe.glb...) est pris dans
    # Pytheas\navires du dossier principal, pour les seuls fichiers absents du chantier (/XC /XN /XO).
    $origineNavires = Join-Path $racine 'navires'
    $cibleNavires = Join-Path $sortie 'navires'
    $copies = 0
    if (Test-Path -LiteralPath $origineNavires -PathType Container) {
        $code = Executer 'robocopy' @($origineNavires, $cibleNavires, '/E', '/A-:R', '/NFL', '/NDL', '/NJH', '/NP')
        if ($code -ge 8) { throw "Copie des navires vers $cibleNavires echouee (robocopy, code $code)." }
        $copies = @(Get-ChildItem -LiteralPath $origineNavires -Directory).Count
    }
    $principal = Join-Path $auDessus 'Pytheas\navires'
    $complement = ''
    if ($auDessus -and (Test-Path -LiteralPath $principal -PathType Container) -and
            (Split-Path -Parent $principal) -ne $racine -and $principal -ne $origineNavires) {
        $avant = @(Get-ChildItem -LiteralPath $cibleNavires -Recurse -File).Count
        $code = Executer 'robocopy' @($principal, $cibleNavires, '/E', '/XC', '/XN', '/XO', '/A-:R', '/NFL', '/NDL', '/NJH', '/NP')
        if ($code -ge 8) { throw "Copie des navires de $principal echouee (robocopy, code $code)." }
        $apres = @(Get-ChildItem -LiteralPath $cibleNavires -Recurse -File).Count
        $copies = @(Get-ChildItem -LiteralPath $cibleNavires -Directory).Count
        $complement = " dont $($apres - $avant) fichier(s) absents du chantier pris dans $principal,"
    }
    $presents = @(Get-ChildItem -LiteralPath $cibleNavires -Directory).Count
    $fiches = @(Get-ChildItem -LiteralPath $cibleNavires -Recurse -Filter navire.toml -File)
    $plusAncien = if ($fiches.Count) { ($fiches | Sort-Object LastWriteTime | Select-Object -First 1).LastWriteTime.ToString('dd/MM/yyyy') } else { 'aucune' }
    $consoles = PoserConsoles
    return "$copies navire(s) copie(s) ($presents present(s) dans la sortie,$complement navire.toml le plus ancien du $plusAncien), $consoles fichier(s) de console poses, config_locale.exemple.toml, NOTICE_ZONES_NAVIRES.md"
}

function ExporterGodot([string]$godot, [string]$preset, [string]$cible) {
    # Exporte un préréglage du projet Phileas vers $cible ; rend $null si c'est fait, sinon le motif de l'échec.
    Write-Host "Export de $cible ($preset)..."
    $code = Executer $godot @('--headless', '--path', $phileas, '--export-debug', $preset, $cible)
    if ($code -ne 0 -or -not (Test-Path -LiteralPath $cible -PathType Leaf)) {
        # Un export raté peut laisser un exécutable incomplet, et les données en cours d'intégration (.tmp).
        foreach ($extension in '.exe', '.pck', '.tmp', '.apk', '.apk.idsig') {
            Remove-Item -LiteralPath ([IO.Path]::ChangeExtension($cible, $extension)) -Force -ErrorAction SilentlyContinue
        }
        return "échec de l'export « $preset » par Godot (code $code) : voir les messages ci-dessus."
    }
    return $null
}

function LireReglageEditeur([string]$fichier, [string]$cle) {
    # Valeur d'un réglage de l'éditeur de Godot (ligne « cle = "valeur" » de editor_settings-X.Y.tres) ; $null si le
    # fichier ou le réglage manque, ou s'il est vide.
    if (-not (Test-Path -LiteralPath $fichier -PathType Leaf)) { return $null }
    $motif = '^\s*' + [regex]::Escape($cle) + '\s*=\s*"(.*)"\s*$'
    foreach ($ligne in [IO.File]::ReadAllLines($fichier)) {
        if ($ligne -match $motif -and $Matches[1]) { return $Matches[1] }
    }
    return $null
}

function TrouverOutil([object[]]$candidats, [string]$controle) {
    # Premier candidat (paire chemin, origine) dont le dossier contient $controle (motif de Test-Path admis) ;
    # @{ Chemin ; Origine }, ou $null si aucun.
    foreach ($candidat in $candidats) {
        $chemin = $candidat[0]
        if ($chemin -and (Test-Path -Path (Join-Path $chemin $controle))) {
            return @{ Chemin = $chemin; Origine = $candidat[1] }
        }
    }
    return $null
}

function ExporterAndroid([string]$godot, [string]$versionModeles) {
    # 0.17.0 (J9b, facultatif) : Phileas-Instruments.apk dans _SIMU_ESSAI\Phileas-Android, si le modèle d'export Android, le
    # JDK, le SDK et la clé de débogage sont trouvés (en-tête, étape 5 bis). Rend @{ Etat = texte du bilan ;
    # Echec = $true si l'export a été tenté et a échoué }. Outil manquant : pas d'échec, l'état dit ce qui manque.
    $modeles = Join-Path $env:APPDATA "Godot\export_templates\$versionModeles"
    $branche = (($versionModeles -split '\.')[0..1]) -join '.'
    $reglages = Join-Path $env:APPDATA "Godot\editor_settings-$branche.tres"
    $manque = @()
    if (-not (Test-Path -LiteralPath (Join-Path $modeles $modeleAndroid) -PathType Leaf)) {
        $manque += "modèle d'export Android de Godot $versionModeles ($modeles\$modeleAndroid ; $aideModeles)"
    }
    $jdk = TrouverOutil @(
        @((LireReglageEditeur $reglages 'export/android/java_sdk_path'), "réglages de l'éditeur"),
        @($env:JAVA_HOME, 'JAVA_HOME')) 'bin\java.exe'
    if (-not $jdk) { $manque += "JDK 17 (export/android/java_sdk_path des réglages de l'éditeur, ou JAVA_HOME)" }
    $sdk = TrouverOutil @(
        @((LireReglageEditeur $reglages 'export/android/android_sdk_path'), "réglages de l'éditeur"),
        @($env:ANDROID_HOME, 'ANDROID_HOME'), @($env:ANDROID_SDK_ROOT, 'ANDROID_SDK_ROOT')) 'build-tools\*\apksigner.bat'
    if (-not $sdk) {
        $manque += "SDK Android avec ses build-tools (export/android/android_sdk_path des réglages de l'éditeur, ou ANDROID_HOME)"
    }
    # Clé de débogage : celle des réglages de l'éditeur, sinon GODOT_ANDROID_KEYSTORE_DEBUG_PATH, sinon celle que
    # l'éditeur de Godot range dans %APPDATA%\Godot\keystores (donnée alors à Godot par les variables qu'il lit).
    $cle = LireReglageEditeur $reglages 'export/android/debug_keystore'
    $cleParDefaut = $null
    if (-not $cle -and $env:GODOT_ANDROID_KEYSTORE_DEBUG_PATH) { $cle = $env:GODOT_ANDROID_KEYSTORE_DEBUG_PATH }
    if (-not $cle) {
        $cle = Join-Path $env:APPDATA 'Godot\keystores\debug.keystore'
        $cleParDefaut = $cle
    }
    if (-not (Test-Path -LiteralPath $cle -PathType Leaf)) {
        $manque += "clé de débogage ($cle ; installation\NOTICE_ANDROID.md, construction de l'APK)"
    }
    if ($manque.Count -gt 0) {
        return @{ Echec = $false; Etat = "non construit (facultatif) : manque " + ($manque -join ' ; ') + '.' }
    }
    Write-Host "JDK : $($jdk.Chemin) ($($jdk.Origine)) ; SDK Android : $($sdk.Chemin) ($($sdk.Origine)) ; clé : $cle"

    if (Test-Path -LiteralPath $sortieAndroid) { Remove-Item -LiteralPath $sortieAndroid -Recurse -Force }
    New-Item -ItemType Directory -Force -Path $sortieAndroid | Out-Null
    # Godot prend ses réglages d'éditeur, sinon ces variables (posées le temps de l'export seulement).
    $variables = @{ JAVA_HOME = $jdk.Chemin; ANDROID_HOME = $sdk.Chemin }
    if ($cleParDefaut) {
        $variables['GODOT_ANDROID_KEYSTORE_DEBUG_PATH'] = $cleParDefaut
        $variables['GODOT_ANDROID_KEYSTORE_DEBUG_USER'] = 'androiddebugkey'
        $variables['GODOT_ANDROID_KEYSTORE_DEBUG_PASSWORD'] = 'android'
    }
    $precedentes = @{}
    foreach ($nom in $variables.Keys) {
        $precedentes[$nom] = [Environment]::GetEnvironmentVariable($nom, 'Process')
        [Environment]::SetEnvironmentVariable($nom, $variables[$nom], 'Process')
    }
    try {
        $motif = ExporterGodot $godot 'Phileas Android' $apk
    } finally {
        foreach ($nom in $precedentes.Keys) { [Environment]::SetEnvironmentVariable($nom, $precedentes[$nom], 'Process') }
    }
    if ($motif) { return @{ Echec = $true; Etat = "Phileas Android : $motif" } }
    # Signature v4 à part (.idsig) : inutile pour installer l'APK à la main.
    Remove-Item -LiteralPath "$apk.idsig" -Force -ErrorAction SilentlyContinue
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'NOTICE_ANDROID.md') -Destination $sortieAndroid -Force
    $taille = [math]::Round((Get-Item -LiteralPath $apk).Length / 1MB, 1)
    return @{ Echec = $false; Etat = "construit : $apk ($taille Mo)" }
}

function ExporterPhileas {
    # Exporte Pytheas-Instructeur.exe (_SIMU_ESSAI\Pytheas), Phileas-Vue.exe et Phileas-Instruments.exe (_SIMU_ESSAI\Phileas). Rend
    # @{ Etat = texte du bilan ;
    # Echec = $true si l'export a été tenté et a échoué ; Android = bilan de l'APK (0.17.0) }. Godot ou modèles
    # d'export absents : pas d'échec, l'état dit comment y remédier.
    Write-Host "Recherche de Godot, comme le lanceur..."
    $godot = LireLigne $python @('-c', 'from pytheas.lanceur import afficher_godot; raise SystemExit(afficher_godot())')
    if (-not $godot) {
        return @{ Echec = $false; Etat = "non construit : Godot introuvable (motif ci-dessus). Pour l'installer avec ses modèles d'export : $aideModeles" }
    }
    # L'exécutable fenêtré de Godot rend la main aussitôt, sans rien écrire sur une sortie redirigée : son enveloppe
    # console voisine (..._console.exe, celle que désigne GODOT_PYTHEAS après installer_godot) est prise à sa place.
    if ($godot -match '\.exe$' -and $godot -notmatch '_console\.exe$') {
        $console = $godot -replace '\.exe$', '_console.exe'
        if (Test-Path -LiteralPath $console -PathType Leaf) { $godot = $console }
    }
    $versionGodot = LireLigne $godot @('--version')
    if (-not $versionGodot -or $versionGodot -notmatch '^(\d+\.\d+(?:\.\d+)?\.[A-Za-z0-9_]+)\.') {
        return @{ Echec = $true; Etat = "non construit : version de Godot illisible ($godot --version). Donner l'exécutable console de Godot (Godot_v..._console.exe) : variable GODOT_PYTHEAS ou [chemins] godot de config_locale.toml." }
    }
    # « 4.7.2.stable.official.ed1daf0bf » : les modèles d'export de cette version sont rangés sous « 4.7.2.stable ».
    $versionModeles = $Matches[1]
    Write-Host "Godot $versionGodot : $godot"
    $modeles = Join-Path $env:APPDATA "Godot\export_templates\$versionModeles"
    if (-not (Test-Path -LiteralPath (Join-Path $modeles $modeleWindows) -PathType Leaf)) {
        return @{ Echec = $false; Etat = "non construit : modèles d'export de Godot $versionModeles absents ($modeles). Pour les installer : $aideModeles, puis relancer installation\construire.bat." }
    }

    Copy-Item -LiteralPath $modelePreset -Destination (Join-Path $phileas 'export_presets.cfg') -Force
    Write-Host "Importation des ressources du projet Phileas..."
    $code = Executer $godot @('--headless', '--path', $phileas, '--import')
    if ($code -ne 0) {
        return @{ Echec = $true; Etat = "échec de l'importation des ressources par Godot (code $code) : voir les messages ci-dessus." }
    }
    $motif = ExporterGodot $godot 'Pytheas Instructeur' $instructeurExe
    if ($motif) { return @{ Echec = $true; Etat = "poste instructeur : $motif" } }
    # _SIMU_ESSAI\Phileas : recréé à chaque construction (les cabines autonomes, rien d'autre que leurs exécutables et la
    # notice ; un Phileas.exe d'avant la 0.16.0 disparaît).
    if (Test-Path -LiteralPath $sortiePhileas) { Remove-Item -LiteralPath $sortiePhileas -Recurse -Force }
    New-Item -ItemType Directory -Force -Path $sortiePhileas | Out-Null
    # Phileas Vue : préréglage « Windows Desktop » (fonction « vue ») ; Phileas Instruments : sans aucune 3D.
    $motif = ExporterGodot $godot 'Windows Desktop' $phileasExe
    if ($motif) { return @{ Echec = $true; Etat = "Phileas Vue : $motif" } }
    $motif = ExporterGodot $godot 'Phileas Instruments' $instrumentsExe
    if ($motif) { return @{ Echec = $true; Etat = "Phileas Instruments : $motif" } }
    # J20 (0.39.0) : Phileas Radar, le seul rôle radar, sans 3D.
    $motif = ExporterGodot $godot 'Phileas Radar' $radarExe
    if ($motif) { return @{ Echec = $true; Etat = "Phileas Radar : $motif" } }
    # J18 : Phileas ECDIS, le seul rôle ecdis, sans 3D.
    $motif = ExporterGodot $godot 'Phileas ECDIS' $ecdisExe
    if ($motif) { return @{ Echec = $true; Etat = "Phileas ECDIS : $motif" } }
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'LISEZMOI_PHILEAS.txt') -Destination (Join-Path $sortiePhileas 'LISEZMOI.txt') -Force
    # 0.17.0 (J9b) : modèle de lancement des écrans de cabine d'un PC (démarrage automatique proposé, pas installé).
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'ecran_cabine.bat') -Destination (Join-Path $sortiePhileas 'ecran_cabine.bat') -Force
    # 5 bis (0.17.0, J9b) : APK Android, facultatif.
    $android = @{ Echec = $false; Etat = 'non construit (-SansAndroid)' }
    if (-not $SansAndroid) {
        Write-Host "`nExport de Phileas Instruments pour Android (facultatif)..."
        $android = ExporterAndroid $godot $versionModeles
    }
    return @{ Echec = $android.Echec; Etat = "construits : $instructeurExe, $phileasExe et $instrumentsExe";
              Android = $android.Etat }
}

Write-Host "=== Pytheas : construction des exécutables ===`n"
# Sorties des programmes lancés (Python, Godot) en UTF-8, le temps de la construction : réglages rétablis à la fin.
$encodagePrecedent = [Console]::OutputEncoding
$ioPrecedent = $env:PYTHONIOENCODING
try { [Console]::OutputEncoding = New-Object Text.UTF8Encoding $false } catch { }   # sans console : sans objet
$env:PYTHONIOENCODING = 'utf-8'
Push-Location -LiteralPath $racine
try {
    # --- 1. Contrôles -------------------------------------------------------------------------
    if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
        throw "Environnement Python absent ($python) : lancer d'abord $aideDependances."
    }
    $versionPyInstaller = LireLigne $python @('-m', 'PyInstaller', '--version')
    if (-not $versionPyInstaller) {
        throw "PyInstaller absent de .venv : lancer d'abord $aideDependances (il installe l'extra construction)."
    }
    Write-Host "Python : $python"
    Write-Host "PyInstaller $versionPyInstaller"

    # --- 2. Pytheas.exe -----------------------------------------------------------------------
    # PyInstaller recrée _SIMU_ESSAI\Pytheas : la configuration locale et les enregistrements qu'on y a posés (rapports du
    # banc d'essais de Pytheas.exe) sont mis de côté, puis remis, même si PyInstaller échoue.
    $configLocale = Join-Path $sortie 'config_locale.toml'
    $configGardee = $null
    if (Test-Path -LiteralPath $configLocale -PathType Leaf) {
        $configGardee = [IO.File]::ReadAllBytes($configLocale)
    }
    $gardes = @()
    foreach ($dossier in 'enregistrements', 'monde', 'navires', 'modeles_tiers') {
        $place = Join-Path $sortie $dossier
        $garde = Join-Path $dist "$dossier.garde"
        if (Test-Path -LiteralPath $garde) {
            throw ("$garde existe (reste d'une construction interrompue) : le remettre en $place, puis relancer.")
        }
        if (Test-Path -LiteralPath $place -PathType Container) {
            Move-Item -LiteralPath $place -Destination $garde
            $gardes += ,@($garde, $place, $dossier)
        }
    }
    Write-Host "`nConstruction de Pytheas.exe par PyInstaller (quelques minutes)..."
    try {
        $code = Executer $python @('-m', 'PyInstaller', '--noconfirm', '--clean', '--log-level', 'WARN',
                                   '--onedir', '--console', '--name', 'Pytheas',
                                   '--collect-submodules', 'pytheas', '--paths', $racine,
                                   '--add-data', "$(Join-Path $racine 'pytheas\banc_essais\scenarios');pytheas\banc_essais\scenarios",
                                   '--specpath', $build, '--workpath', $build, '--distpath', $dist, $entree)
    } finally {
        if ($null -ne $configGardee -and -not (Test-Path -LiteralPath $configLocale)) {
            New-Item -ItemType Directory -Force -Path $sortie | Out-Null
            [IO.File]::WriteAllBytes($configLocale, $configGardee)
            Write-Host "config_locale.toml de _SIMU_ESSAI\Pytheas gardé."
        }
        foreach ($g in $gardes) {
            New-Item -ItemType Directory -Force -Path $sortie | Out-Null
            Move-Item -LiteralPath $g[0] -Destination $g[1]
            Write-Host "$($g[2])\ de _SIMU_ESSAI\Pytheas garde."
        }
    }
    if ($code -ne 0 -or -not (Test-Path -LiteralPath $pytheasExe -PathType Leaf)) {
        throw "PyInstaller a échoué (code $code) : voir les messages ci-dessus."
    }

    # --- 3. Bibliothèque ----------------------------------------------------------------------
    Write-Host "`nCopie de la bibliothèque..."
    $bibliotheque = CopierBibliotheque
    # Toutes les zones de monde\ du depot de construction, comme manche l'etait seule (0.29.0) : chaque zone en miroir de la
    # source (/MIR : une tuile retiree de la source disparait de la cible ; les zones de la cible absentes de la source
    # restent), carte\ (rendus S-57 et cles_rendu_s57.json) a part et sans purge : le serveur ne refait un rendu que si la
    # cle (SHA-256 de la cellule, empreinte du code) a change (rendu_s57.py) ; ceux de la cible absents de la source restent.
    # Depuis un chantier, une zone absente du chantier est prise dans Pytheas\monde du dossier principal.
    $zones = [ordered]@{}
    foreach ($d in @(Get-ChildItem -LiteralPath (Join-Path $racine 'monde') -Directory -ErrorAction SilentlyContinue)) { $zones[$d.Name] = $d.FullName }
    $mondePrincipal = Join-Path $auDessus 'Pytheas\monde'
    if ($auDessus -and (Split-Path -Parent $mondePrincipal) -ne $racine -and (Test-Path -LiteralPath $mondePrincipal -PathType Container)) {
        foreach ($d in @(Get-ChildItem -LiteralPath $mondePrincipal -Directory)) {
            if (-not $zones.Contains($d.Name)) { $zones[$d.Name] = $d.FullName }
        }
    }
    $bilanZones = @()
    foreach ($nom in $zones.Keys) {
        $mondeSource = $zones[$nom]
        $mondeCible = Join-Path $sortie "monde\$nom"
        $code = Executer 'robocopy' @($mondeSource, $mondeCible, '/MIR', '/A-:R', '/XD', (Join-Path $mondeSource 'carte'),
                                     (Join-Path $mondeCible 'carte'), '/NFL', '/NDL', '/NJH', '/NP')
        if ($code -ge 8) { throw "Copie de la zone $nom vers $mondeCible echouee (robocopy, code $code)." }
        if (Test-Path -LiteralPath (Join-Path $mondeSource 'carte') -PathType Container) {
            $code = Executer 'robocopy' @((Join-Path $mondeSource 'carte'), (Join-Path $mondeCible 'carte'), '/E', '/A-:R',
                                         '/NFL', '/NDL', '/NJH', '/NP')
            if ($code -ge 8) { throw "Copie de la carte de la zone $nom echouee (robocopy, code $code)." }
        }
        $version = VersionPaquet $mondeCible
        $origine = if ($mondeSource.StartsWith($racine, [StringComparison]::OrdinalIgnoreCase)) { '' } else { ' [dossier principal]' }
        $bilanZones += "$nom ($version)$origine"
    }
    $bibliotheque += ", " + $zones.Count + " zone(s) de monde\ copiee(s) : " + ($bilanZones -join ', ')
    # Index des modeles recus (le reste de modeles_tiers n'est pas livre).
    $lisezmoi = Join-Path $racine 'modeles_tiers\LISEZMOI.md'
    if (Test-Path -LiteralPath $lisezmoi -PathType Leaf) {
        New-Item -ItemType Directory -Force -Path (Join-Path $sortie 'modeles_tiers') | Out-Null
        Copy-Item -LiteralPath $lisezmoi -Destination (Join-Path $sortie 'modeles_tiers') -Force
        Set-ItemProperty -LiteralPath (Join-Path $sortie 'modeles_tiers\LISEZMOI.md') -Name IsReadOnly -Value $false
    }

    # --- 4. Contrôle de l'exécutable ----------------------------------------------------------
    $versionPytheas = LireLigne $pytheasExe @('--version')
    if (-not $versionPytheas) { throw "$pytheasExe ne démarre pas : voir les messages ci-dessus." }

    # --- 5. Pytheas-Instructeur.exe, Phileas-Vue.exe, Phileas-Instruments.exe ---------------
    Write-Host "`nExport du poste instructeur et des cabines Phileas Vue et Phileas Instruments..."
    $phileasResultat = ExporterPhileas

    Write-Host "`n=== Bilan ==="
    Write-Host "  Pytheas.exe  : construit : $pytheasExe ($versionPytheas)"
    Write-Host "  Bibliothèque : $bibliotheque"
    Write-Host "  Godot        : $($phileasResultat.Etat)"
    $etatAndroid = $phileasResultat.Android
    if (-not $etatAndroid) { $etatAndroid = 'non construit : cabines Windows non construites (ci-dessus).' }
    Write-Host "  Android      : $etatAndroid"
    Write-Host "`nDeux dossiers autonomes, à copier tels quels :"
    Write-Host "  $sortie : serveur et poste instructeur ; lancer Pytheas.exe (le serveur ouvre le poste instructeur)."
    Write-Host "  $sortiePhileas : cabines élèves ; lancer Phileas-Vue.exe (vue 3D) et Phileas-Instruments.exe (conning,"
    Write-Host "    instruments, ECDIS provisoire), sur ce PC ou d'autres, qui se connectent au serveur."
    if (Test-Path -LiteralPath $apk -PathType Leaf) {
        Write-Host "  $sortieAndroid : Phileas Instruments pour tablette et téléphone Android (NOTICE_ANDROID.md)."
    }
    if (-not (Test-Path -LiteralPath $instructeurExe -PathType Leaf)) {
        Write-Host "Sans Pytheas-Instructeur.exe, Pytheas.exe ne lance que le serveur seul : Pytheas.exe --sans-instructeur."
    }
    if ($phileasResultat.Echec) { exit 1 }
    exit 0
} catch {
    Write-Host "`nERREUR : $($_.Exception.Message)" -ForegroundColor Red
    exit 1
} finally {
    Pop-Location
    $env:PYTHONIOENCODING = $ioPrecedent
    try { [Console]::OutputEncoding = $encodagePrecedent } catch { }
}
