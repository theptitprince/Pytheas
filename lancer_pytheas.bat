@echo off
rem ETDEL (c) 2026 - lancement de Pytheas : serveur de simulation et poste instructeur (double-clic)
rem
rem Usage : lancer_pytheas.bat                            preparation vide, poste instructeur ouvert par le serveur
rem         lancer_pytheas.bat --scenario mon_exercice    preparation de depart : ce scenario (pas encore lance)
rem         lancer_pytheas.bat --cabine                   essai sur un PC : ouvre aussi une cabine Phileas
rem         lancer_pytheas.bat --liste                    scenarios disponibles
rem         lancer_pytheas.bat --sans-instructeur         serveur seul, jusqu'a Ctrl+C
rem Toutes les options sont celles de "python -m pytheas.lanceur --help".
rem
rem Python : .venv\Scripts\python.exe s'il existe (installation\installer_dependances.bat le cree),
rem sinon "py -3", avec ce depot dans PYTHONPATH.
rem Fermer le poste instructeur n'arrete pas le serveur (Entree dans la console le rouvre). Les cabines
rem (Phileas-Vue.exe, Phileas-Instruments.exe) se lancent a part. En cas d'erreur, la fenetre attend une touche
rem pour laisser lire le message (double-clic).
rem Fichier en ASCII pur : cmd lit mal un .bat accentue.
setlocal
set "PYTHON_VENV=%~dp0.venv\Scripts\python.exe"

if exist "%PYTHON_VENV%" (
    "%PYTHON_VENV%" -m pytheas.lanceur %*
    goto fin
)

where py >nul 2>&1
if errorlevel 1 (
    echo Python introuvable : ni .venv\Scripts\python.exe ni la commande py.
    echo Installer Python 3.13 ou plus recent, puis lancer installation\installer_dependances.bat.
    set "CODE=9009"
    goto attente
)
if defined PYTHONPATH (
    set "PYTHONPATH=%~dp0;%PYTHONPATH%"
) else (
    set "PYTHONPATH=%~dp0"
)
py -3 -m pytheas.lanceur %*

:fin
set "CODE=%errorlevel%"
if "%CODE%"=="0" exit /b 0
echo.
echo Pytheas s'est arrete avec le code %CODE% : voir les messages ci-dessus.
echo Si un module Python manque : installation\installer_dependances.bat

:attente
echo.
pause
exit /b %CODE%
