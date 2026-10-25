@echo off
:: ETDEL © 2026 — lanceur de l'installation de Godot (toute la logique est dans installer_godot.ps1)
::
:: Usage : installer_godot.bat           installe l'éditeur Godot (version figée du projet)
::         installer_godot.bat modeles   installe aussi les modèles d'export (environ 1 Go)
::
:: Ce fichier ne contient d'accents que dans ses commentaires : cmd lit mal un .bat accentué
:: (décalage des lignes en UTF-8), les messages sont donc affichés par le script PowerShell.
:: -ExecutionPolicy Bypass ne vaut que pour ce lancement ; aucun réglage de Windows n'est modifié.
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0installer_godot.ps1" %*
set "CODE=%errorlevel%"
echo.
pause
exit /b %CODE%
