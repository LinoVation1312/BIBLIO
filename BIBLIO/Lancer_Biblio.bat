@echo off
setlocal EnableExtensions

rem Lancer_Biblio.bat — double-clic pour lancer Biblio (Windows)
rem Prérequis: Python 3 installé (py launcher recommandé)

set "DIR=%~dp0"
cd /d "%DIR%"

where py >nul 2>nul
if %errorlevel%==0 (
  py -3 "%DIR%server.py"
  goto :done
)

where python >nul 2>nul
if %errorlevel%==0 (
  python "%DIR%server.py"
  goto :done
)

echo.
echo Python 3 introuvable.
echo Installez Python: https://www.python.org/downloads/
echo (cochez "Add python.exe to PATH") puis relancez.
echo.
pause

:done
endlocal
