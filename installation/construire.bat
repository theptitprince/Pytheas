@echo off
rem ETDEL (c) 2026 - construction de _SIMU_ESSAI\Pytheas (serveur, instructeur) et _SIMU_ESSAI\Phileas (cabine) par construire.ps1
rem
rem Usage : installation\construire.bat              construit _SIMU_ESSAI\Pytheas\ et _SIMU_ESSAI\Phileas\ puis attend une touche
rem         installation\construire.bat sans_pause   idem, sans attendre : appel depuis un autre script
rem
rem Prealables : installation\installer_dependances.bat (environnement .venv avec PyInstaller) ; pour
rem les cabines, Godot et ses modeles d'export : installation\installer_godot.bat modeles.
rem Resultat : deux dossiers autonomes a copier tels quels : _SIMU_ESSAI\Pytheas\ (Pytheas.exe, Pytheas-Instructeur.exe,
rem monde\ et navires\ vides) et _SIMU_ESSAI\Phileas\ (Phileas-Vue.exe et Phileas-Instruments.exe, les cabines eleves, pour ce
rem PC ou un autre) ; facultatif (0.17.0) : _SIMU_ESSAI\Phileas-Android\ (Phileas-Instruments.apk et NOTICE_ANDROID.md),
rem si le JDK, le SDK Android et le modele d'export Android de Godot sont installes (sinon le bilan dit ce qui
rem manque). Sans l'APK : powershell -NoProfile -ExecutionPolicy Bypass -File installation\construire.ps1 -SansAndroid
rem Codes de sortie : ceux de construire.ps1, 0 si la construction a reussi, 1 sinon ; 2 argument inconnu.
rem Fichier en ASCII pur : cmd lit mal un .bat accentue ; les messages sont affiches par construire.ps1.
rem -ExecutionPolicy Bypass ne vaut que pour ce lancement ; aucun reglage de Windows n'est modifie.
setlocal
if not "%~1"=="" if /i not "%~1"=="sans_pause" (
    echo Argument inconnu : %~1. Seul sans_pause est reconnu.
    exit /b 2
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0construire.ps1"
set "CODE=%errorlevel%"
if /i "%~1"=="sans_pause" exit /b %CODE%
echo.
pause
exit /b %CODE%
