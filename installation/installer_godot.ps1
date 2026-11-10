# ETDEL © 2026 — installation de Godot pour Phileas (éditeur standard GDScript, version figée du projet)
#
# Lancé par installer_godot.bat (double-clic), ou directement :
#   powershell -NoProfile -ExecutionPolicy Bypass -File installation\installer_godot.ps1 [modeles]
# L'option « modeles » installe aussi les modèles d'export (nécessaires pour produire Phileas-Vue.exe et
# Phileas-Instruments.exe, environ 1 Go).
#
# Télécharge la version officielle sur GitHub (godotengine/godot), vérifie son empreinte SHA-512 publiée,
# l'installe dans %LOCALAPPDATA%\Programs\Godot\<version>\ (aucun droit administrateur), puis :
#   - crée la commande « godot » (%LOCALAPPDATA%\Programs\Godot\bin\godot.cmd) et ajoute ce dossier au PATH de l'utilisateur ;
#   - définit la variable d'utilisateur GODOT_PYTHEAS (chemin de l'exécutable console), utilisée par le lanceur ;
#   - crée un raccourci « Godot <version> » dans le menu Démarrer.
# Relançable sans risque : ce qui est déjà en place n'est pas refait.
# Fichier en UTF-8 avec BOM : Windows PowerShell 5.1 lirait sinon mal les accents.

param([string]$Option = '')

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'   # la barre de progression ralentit fortement Invoke-WebRequest
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

# Version figée en J0 (dernière stable au 25/10/2026). À changer ici ET dans ..\Phileas\project.godot et les README.
$GodotVersion = '4.7.2'
$GodotCanal = 'stable'

$tag = "$GodotVersion-$GodotCanal"
$nom = "Godot_v${tag}_win64"
$urlBase = "https://github.com/godotengine/godot/releases/download/$tag"
$racine = Join-Path $env:LOCALAPPDATA 'Programs\Godot'
$dossier = Join-Path $racine $tag
$bin = Join-Path $racine 'bin'
$binPath = '%LOCALAPPDATA%\Programs\Godot\bin'   # forme écrite dans le PATH (REG_EXPAND_SZ)
$exe = Join-Path $dossier "${nom}_console.exe"
$exeFenetre = Join-Path $dossier "$nom.exe"
$travail = Join-Path $env:TEMP "installation_godot_$tag"
$modeles = Join-Path $env:APPDATA "Godot\export_templates\$GodotVersion.$GodotCanal"

function Telecharger([string]$fichier, [string]$destination) {
    Write-Host "Téléchargement de $fichier depuis github.com/godotengine/godot..."
    Invoke-WebRequest -UseBasicParsing -Uri "$urlBase/$fichier" -OutFile $destination
}

function VerifierEmpreinte([string]$chemin, [string]$nomPublie) {
    $sommes = Join-Path $travail 'SHA512-SUMS.txt'
    if (-not (Test-Path -LiteralPath $sommes)) { Telecharger 'SHA512-SUMS.txt' $sommes }
    $ligne = Get-Content -LiteralPath $sommes | Where-Object { ($_ -split '\s+')[1] -eq $nomPublie } | Select-Object -First 1
    if (-not $ligne) { throw "Empreinte de $nomPublie absente de SHA512-SUMS.txt." }
    $attendue = ($ligne -split '\s+')[0]
    $obtenue = (Get-FileHash -Algorithm SHA512 -LiteralPath $chemin).Hash
    if ($attendue -ne $obtenue) {
        throw "Empreinte SHA-512 de $nomPublie différente de celle publiée : fichier rejeté, rien n'est installé."
    }
    Write-Host "Empreinte SHA-512 conforme : $nomPublie"
}

Write-Host "=== Godot $tag — éditeur standard, GDScript ===`n"
New-Item -ItemType Directory -Force -Path $travail | Out-Null
try {
    # --- 1. Éditeur ---------------------------------------------------------------------
    if (Test-Path -LiteralPath $exe) {
        Write-Host "Déjà installé : $dossier"
    } else {
        $zip = Join-Path $travail "$nom.exe.zip"
        Telecharger "$nom.exe.zip" $zip
        VerifierEmpreinte $zip "$nom.exe.zip"
        Write-Host "Installation dans $dossier..."
        Expand-Archive -LiteralPath $zip -DestinationPath $dossier -Force
        if (-not (Test-Path -LiteralPath $exe)) { throw "Exécutable absent de l'archive : $exe" }
    }

    # --- 2. Commande « godot » ------------------------------------------------------------
    # Chemin écrit avec %LOCALAPPDATA% : le .cmd reste en ASCII quel que soit le nom du compte.
    New-Item -ItemType Directory -Force -Path $bin | Out-Null
    $commande = "@`"%LOCALAPPDATA%\Programs\Godot\$tag\${nom}_console.exe`" %*"
    Set-Content -LiteralPath (Join-Path $bin 'godot.cmd') -Value $commande -Encoding Ascii
    Write-Host "Commande créée : $bin\godot.cmd"

    # --- 3. PATH et GODOT_PYTHEAS de l'utilisateur ---------------------------------------
    # PATH lu brut (variables non développées) et réécrit en REG_EXPAND_SZ, pour ne rien altérer.
    $cle = 'HKCU:\Environment'
    $path = (Get-Item $cle).GetValue('Path', '', 'DoNotExpandEnvironmentNames')
    $elements = @($path -split ';' | Where-Object { $_ })
    $developpes = @($elements | ForEach-Object { [Environment]::ExpandEnvironmentVariables($_).TrimEnd('\') })
    if ($developpes -notcontains $bin.TrimEnd('\')) {
        New-ItemProperty -Path $cle -Name Path -PropertyType ExpandString -Value (($elements + $binPath) -join ';') -Force | Out-Null
        Write-Host "Ajouté au PATH de l'utilisateur : $binPath"
    } else {
        Write-Host "PATH de l'utilisateur déjà à jour."
    }
    # SetEnvironmentVariable prévient aussi les nouvelles fenêtres du changement de PATH.
    [Environment]::SetEnvironmentVariable('GODOT_PYTHEAS', $exe, 'User')
    Write-Host "Variable d'utilisateur GODOT_PYTHEAS = $exe"

    # --- 4. Raccourci du menu Démarrer (sans conséquence s'il échoue) ---------------------
    try {
        $raccourci = (New-Object -ComObject WScript.Shell).CreateShortcut(
            (Join-Path ([Environment]::GetFolderPath('Programs')) "Godot $GodotVersion.lnk"))
        $raccourci.TargetPath = $exeFenetre
        $raccourci.WorkingDirectory = $dossier
        $raccourci.Save()
        Write-Host "Raccourci créé dans le menu Démarrer : Godot $GodotVersion"
    } catch {
        Write-Host "Raccourci du menu Démarrer non créé (sans conséquence) : $($_.Exception.Message)"
    }

    # --- 5. Modèles d'export (facultatif) ------------------------------------------------
    if ($Option -eq 'modeles') {
        if (Test-Path -LiteralPath (Join-Path $modeles 'version.txt')) {
            Write-Host "Modèles d'export déjà installés : $modeles"
        } else {
            # Expand-Archive n'accepte que l'extension .zip : le .tpz (une archive zip) est enregistré sous ce nom.
            $tpz = "Godot_v${tag}_export_templates.tpz"
            $zipModeles = Join-Path $travail 'modeles_export.zip'
            Write-Host "`nModèles d'export : environ 1 Go, patience."
            Telecharger $tpz $zipModeles
            VerifierEmpreinte $zipModeles $tpz
            $extraits = Join-Path $travail 'modeles'
            Expand-Archive -LiteralPath $zipModeles -DestinationPath $extraits -Force
            New-Item -ItemType Directory -Force -Path $modeles | Out-Null
            Copy-Item -Path (Join-Path $extraits 'templates\*') -Destination $modeles -Recurse -Force
            Write-Host "Modèles d'export installés : $modeles"
        }
    } elseif ($Option) {
        Write-Host "Option inconnue ignorée : $Option (seule « modeles » existe)."
    }

    # --- 6. Contrôle ---------------------------------------------------------------------
    Write-Host "`nVersion installée :"
    & $exe --version
    Write-Host "`nTerminé. Ouvrir une NOUVELLE fenêtre de commande pour que « godot » soit reconnu, puis :"
    Write-Host "    godot --path ..\Phileas"
    exit 0
} catch {
    Write-Host "`nERREUR : $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Versions publiées : https://github.com/godotengine/godot/releases"
    exit 1
} finally {
    Remove-Item -LiteralPath $travail -Recurse -Force -ErrorAction SilentlyContinue
}
