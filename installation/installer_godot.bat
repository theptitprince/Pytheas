@echo off
:: ETDEL (c) 2026 - lanceur de l'installation de Godot (toute la logique est dans installer_godot.ps1)
::
:: Usage : installer_godot.bat           installe l'editeur Godot (version figee du projet)
::         installer_godot.bat modeles   installe aussi les modeles d'export (environ 1 Go)
::
:: Fichier en ASCII pur, commentaires compris : cmd lit mal un .bat accentue (decalage des lignes
:: en UTF-8), les messages sont donc affiches par le script PowerShell.
:: -ExecutionPolicy Bypass ne vaut que pour ce lancement ; aucun reglage de Windows n'est modifie.
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0installer_godot.ps1" %*
set "CODE=%errorlevel%"
echo.
pause
exit /b %CODE%
