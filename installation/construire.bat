@echo off
rem ETDEL (c) 2026 - construction de dist\Pytheas (serveur, instructeur) et dist\Phileas (cabine) par construire.ps1
rem
rem Usage : installation\construire.bat              construit dist\Pytheas\ et dist\Phileas\ puis attend une touche
rem         installation\construire.bat sans_pause   idem, sans attendre : appel depuis un autre script
rem
rem Prealables : installation\installer_dependances.bat (environnement .venv avec PyInstaller) ; pour
rem Phileas.exe, Godot et ses modeles d'export : installation\installer_godot.bat modeles.
rem Resultat : deux dossiers autonomes a copier tels quels : dist\Pytheas\ (Pytheas.exe, Pytheas-Instructeur.exe,
rem bibliotheque, fiches) et dist\Phileas\ (Phileas.exe, la cabine eleve, pour ce PC ou un autre).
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
