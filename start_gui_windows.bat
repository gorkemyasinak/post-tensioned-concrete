@echo off
rem ptconcrete - start the graphical user interface on Windows (double-click this file).
rem First run: creates a private Python environment in .venv and installs ptconcrete (about 1 minute).
cd /d "%~dp0"
set "PY=python"
where py >nul 2>nul && set "PY=py -3"
if exist ".venv\Scripts\python.exe" goto installed
%PY% -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)" >nul 2>nul
if errorlevel 1 goto nopython
echo Creating the Python environment (first run only)...
%PY% -m venv .venv
if errorlevel 1 goto fail
:installed
if exist ".venv\installed.flag" goto run
echo Installing ptconcrete and its dependencies (numpy, markdown)...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -e .
if errorlevel 1 goto fail
echo ok> ".venv\installed.flag"
:run
echo Starting ptconcrete. Your browser will open; keep this window open while you work.
".venv\Scripts\python.exe" -m ptconcrete.cli gui
goto end
:nopython
echo.
echo Python 3.11 or newer was not found.
echo Install it from https://www.python.org/downloads/ and tick "Add python.exe to PATH",
echo then double-click this file again.
pause
exit /b 1
:fail
echo.
echo Installation failed - see the messages above. Delete the .venv folder and try again.
pause
exit /b 1
:end
