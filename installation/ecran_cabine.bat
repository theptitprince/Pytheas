@echo off
rem ETDEL (c) 2026 - ecrans de cabine d un PC : une fenetre Phileas par ecran, installee par l instructeur
rem
rem A adapter sur chaque PC de la cabine (0.17.0) : adresse du serveur (affichee au poste instructeur,
rem "Cabines : 192.168.x.y - port N"), puis une ligne "start" par ecran du PC :
rem   Phileas-Vue.exe          ecran de vue (vue 3D, panoramique)
rem   Phileas-Instruments.exe  conduite, instruments, onglets
rem   --ecran N                ecran de Windows (0 : le premier, 1 : le deuxieme...)
rem Chaque fenetre s ouvre en fenetre sur son ecran, affiche son grand numero et attend que l instructeur
rem l installe au configurateur (onglet Cabines), qui choisit le plein ecran de chaque place ; un ecran deja
rem installe reprend sa place. Si le serveur
rem n est pas la, chaque fenetre attend et se reconnecte d elle-meme.
rem Demarrage automatique (propose, pas installe) : Win+R, shell:startup, y deposer un RACCOURCI vers ce fichier.

setlocal
set SERVEUR=192.168.1.10
set PORT=47300
cd /d "%~dp0"

start "" "%~dp0Phileas-Vue.exe" -- --serveur %SERVEUR% --port-tcp %PORT% --configuration --ecran 0
rem start "" "%~dp0Phileas-Vue.exe" -- --serveur %SERVEUR% --port-tcp %PORT% --configuration --ecran 1
rem start "" "%~dp0Phileas-Instruments.exe" -- --serveur %SERVEUR% --port-tcp %PORT% --configuration --ecran 2
