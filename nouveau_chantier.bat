@echo off
rem ETDEL (c) 2026 - chantiers du depot unique _SIMU : une copie de travail par agent (voir LISEZMOI.md)
rem   nouveau_chantier.bat cartes      cree le dossier chantiers\cartes (copie du depot entier), sur sa branche chantier/cartes
rem   nouveau_chantier.bat             liste les chantiers
setlocal
set "PYTHON_VENV=%~dp0Pytheas\.venv\Scripts\python.exe"
if "%~1"=="" (
    "%PYTHON_VENV%" "%~dp0chantier.py" liste
) else (
    "%PYTHON_VENV%" "%~dp0chantier.py" nouveau %1
)
pause
