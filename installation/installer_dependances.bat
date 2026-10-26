@echo off
rem ETDEL (c) 2026 - installation des dependances de Pytheas : environnement Python .venv, paquets, Godot
rem
rem Usage : installation\installer_dependances.bat [outils] [modeles] [sans_pause] [a_blanc]
rem   sans argument  cree .venv a la racine du depot s'il manque, installe le paquet pytheas en mode
rem                  editable avec les extras serveur, banc, dev et construction, puis Godot
rem                  (installer_godot.ps1 : editeur, commande godot, variable GODOT_PYTHEAS)
rem   outils         ajoute l'extra outils : atelier de zones, rasterio, pyogrio, shapely, laspy...
rem   modeles        installe aussi les modeles d'export de Godot, environ 1 Go : necessaires pour
rem                  construire Phileas.exe avec installation\construire.bat
rem   sans_pause     n'attend pas une touche a la fin : appel depuis un autre script
rem   a_blanc        affiche ce qui serait fait, sans rien creer ni installer
rem Les arguments se combinent, dans n'importe quel ordre. Relancable sans risque : ce qui est deja
rem en place est garde.
rem
rem Python : "py -3" (lanceur de python.org), sinon "python" ; 3.13 ou plus recent, 64 bits.
rem Codes de sortie : 0 tout est installe ; 1 Python absent, trop ancien ou 32 bits ; 2 argument
rem   inconnu ; 3 environnement .venv, pip ou paquets ; 4 Godot ; 5 controle final.
rem Fichier en ASCII pur : cmd lit mal un .bat accentue ; les messages sont donc sans accents.
rem -ExecutionPolicy Bypass ne vaut que pour le lancement de installer_godot.ps1 ; aucun reglage de
rem Windows n'est modifie.
setlocal
rem Dossier de ce script, lu avant tout shift : shift decale aussi %0.
set "ICI=%~dp0"
set "CODE=0"
set "OUTILS="
set "OPTION_GODOT="
set "PAUSE_FIN=oui"
set "A_BLANC="
set "FAIRE="
set "DANS_DEPOT="
set "INCONNU="

rem Tous les arguments sont lus avant de refuser un inconnu : sans_pause vaut ou qu'il soit.
:arguments
if "%~1"=="" goto arguments_lus
if /i "%~1"=="outils" (
    set "OUTILS=oui"
) else if /i "%~1"=="modeles" (
    set "OPTION_GODOT=modeles"
) else if /i "%~1"=="sans_pause" (
    set "PAUSE_FIN=non"
) else if /i "%~1"=="a_blanc" (
    set "A_BLANC=oui"
) else (
    set "INCONNU=%~1"
)
shift
goto arguments
:arguments_lus
rem Messages qui citent un argument ou un chemin : hors de tout bloc entre parentheses, car cmd developpe
rem %VARIABLE% a la lecture du bloc et une parenthese du texte (dossier "Mes projets (2026)") le fermerait.
if not defined INCONNU goto arguments_valides
echo ERREUR : argument inconnu : %INCONNU%
echo Arguments possibles : outils, modeles, sans_pause, a_blanc.
set "CODE=2"
goto fin
:arguments_valides

set "EXTRAS=serveur,banc,dev,construction"
if defined OUTILS set "EXTRAS=%EXTRAS%,outils"
rem A blanc, chaque commande qui cree ou installe quelque chose est affichee au lieu d'etre executee.
if defined A_BLANC set "FAIRE=call :afficher_a_blanc"

pushd "%ICI%.."
if not errorlevel 1 goto dans_depot
echo ERREUR : dossier du depot inaccessible : %ICI%..
set "CODE=3"
goto fin
:dans_depot
set "DANS_DEPOT=oui"
set "PYTHON_VENV=%CD%\.venv\Scripts\python.exe"
echo === Pytheas : installation des dependances ===
echo Depot : %CD%
if defined A_BLANC echo Execution a blanc : rien ne sera cree ni installe.
echo.

rem --- 1. Environnement Python .venv -------------------------------------------------------------
if exist "%PYTHON_VENV%" (
    echo Environnement Python deja en place : .venv
    goto verifier_venv
)
call :chercher_python
if errorlevel 1 (
    set "CODE=1"
    goto fin
)
echo Creation de l'environnement Python .venv avec %PYTHON%...
%FAIRE% %PYTHON% -m venv .venv
if errorlevel 1 (
    echo ERREUR : creation de .venv impossible : voir le message ci-dessus.
    set "CODE=3"
    goto fin
)
rem A blanc, .venv n'existe pas : ses controles sont sautes.
if defined A_BLANC goto installer_paquets

:verifier_venv
call :verifier_version "%PYTHON_VENV%"
if errorlevel 1 (
    echo ERREUR : .venv utilise un Python trop ancien ou 32 bits : supprimer le dossier .venv, puis relancer.
    set "CODE=1"
    goto fin
)
"%PYTHON_VENV%" -m pip --version >nul 2>&1
if not errorlevel 1 goto installer_paquets
echo pip absent de .venv : installation par ensurepip...
%FAIRE% "%PYTHON_VENV%" -m ensurepip --upgrade
if errorlevel 1 (
    echo ERREUR : ensurepip n'a pas pu installer pip dans .venv.
    set "CODE=3"
    goto fin
)

rem --- 2. Paquets Python -------------------------------------------------------------------------
:installer_paquets
echo.
echo Mise a jour de pip...
%FAIRE% "%PYTHON_VENV%" -m pip install --upgrade pip
if errorlevel 1 echo ATTENTION : mise a jour de pip impossible ; installation poursuivie avec la version en place.
echo.
echo Installation du paquet pytheas, extras %EXTRAS%...
%FAIRE% "%PYTHON_VENV%" -m pip install -e ".[%EXTRAS%]"
if errorlevel 1 (
    echo ERREUR : installation des paquets impossible : voir les messages de pip ci-dessus.
    set "CODE=3"
    goto fin
)

rem --- 3. Godot ----------------------------------------------------------------------------------
echo.
echo Installation de Godot...
%FAIRE% powershell -NoProfile -ExecutionPolicy Bypass -File "%ICI%installer_godot.ps1" %OPTION_GODOT%
if errorlevel 1 (
    echo ERREUR : installation de Godot inachevee : voir les messages ci-dessus.
    set "CODE=4"
)

rem --- 4. Controle final -------------------------------------------------------------------------
if defined A_BLANC if not exist "%PYTHON_VENV%" goto bilan
echo.
echo Controle final :
"%PYTHON_VENV%" -m pytheas --version
if errorlevel 1 (
    echo ERREUR : le paquet pytheas ne se lance pas depuis .venv.
    if "%CODE%"=="0" set "CODE=5"
)

:bilan
echo.
if defined A_BLANC (
    echo Execution a blanc terminee, code %CODE% : rien n'a ete cree ni installe.
) else if "%CODE%"=="0" (
    echo Installation terminee.
    echo   Lancer Pytheas : lancer_pytheas.bat, a la racine du depot.
    echo   Construire les executables : installation\construire.bat
) else (
    echo Installation inachevee, code %CODE% : voir les messages ci-dessus.
)

:fin
if defined DANS_DEPOT popd
if /i "%PAUSE_FIN%"=="oui" (
    echo.
    pause
)
exit /b %CODE%

rem --- Sous-programmes ---------------------------------------------------------------------------
:chercher_python
rem Python du systeme : "py -3", sinon "python" (attention a l'alias du Microsoft Store, qui n'est
rem pas un Python : il est ecarte par l'essai d'execution). Pose PYTHON ; code 1 si rien ne convient.
set "PYTHON="
py -3 -c "import sys" >nul 2>&1
if not errorlevel 1 (
    set "PYTHON=py -3"
) else (
    python -c "import sys" >nul 2>&1
    if not errorlevel 1 set "PYTHON=python"
)
if not defined PYTHON (
    echo ERREUR : Python introuvable : ni "py -3" ni "python".
    echo Installer Python 3.13 ou plus recent, 64 bits, depuis https://www.python.org/downloads/
    echo en cochant "Add python.exe to PATH", puis relancer ce script.
    exit /b 1
)
echo Python du systeme : %PYTHON%
call :verifier_version %PYTHON%
if errorlevel 1 (
    echo ERREUR : Python 3.13 ou plus recent, 64 bits, est requis : https://www.python.org/downloads/
    exit /b 1
)
exit /b 0

:afficher_a_blanc
rem Execution a blanc : affiche la commande recue en arguments, sans l'executer, et rend le code 0.
echo     [a blanc] %*
exit /b 0

:verifier_version
rem Python donne en arguments : affiche sa version ; code 1 s'il est anterieur a 3.13 ou en 32 bits.
%* -c "import platform, sys; bits = 64 if sys.maxsize > 2**32 else 32; print('  Python', platform.python_version(), bits, 'bits'); sys.exit(0 if sys.version_info >= (3, 13) and bits == 64 else 1)"
exit /b %errorlevel%
