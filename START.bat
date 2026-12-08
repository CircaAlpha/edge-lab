@echo off
title null-edge
cd /d "%~dp0"
echo ==================================================
echo   null-edge - setup and launch
echo ==================================================
echo.

rem ---- 1. Find Python ----
set "PY="
py -3 --version >nul 2>&1 && set "PY=py -3"
if not defined PY python -c "import sys" >nul 2>&1 && set "PY=python"
if not defined PY goto :installpython

rem ---- 2. Private environment in .venv (first run only) ----
if not exist ".venv\Scripts\python.exe" (
  echo Creating a private Python environment in .venv ...
  %PY% -m venv .venv
  if errorlevel 1 goto :venvfail
)

rem ---- 3. Libraries ----
echo Checking libraries (the first run takes a few minutes)...
".venv\Scripts\python.exe" -m pip install --upgrade pip -q --disable-pip-version-check
".venv\Scripts\python.exe" -m pip install -r requirements.txt -q --disable-pip-version-check
if errorlevel 1 goto :pipfail

rem ---- 4. Open the site and the notebook ----
echo.
echo Opening the null-edge site in your browser...
start "" "%~dp0index.html"
echo Starting Jupyter with the research notebook...
echo (Keep this window open while you work. Close it to stop Jupyter.)
echo.
".venv\Scripts\python.exe" -m notebook edge_lab_free.ipynb
goto :end

:installpython
echo Python is not installed. Installing Python 3.12 with winget...
winget install -e --id Python.Python.3.12 --scope user --accept-source-agreements --accept-package-agreements
echo.
echo If the install finished, CLOSE this window and double-click START.bat again.
echo If winget is missing, install Python from https://www.python.org/downloads/
echo (tick "Add python.exe to PATH" during setup), then run START.bat again.
pause
exit /b

:venvfail
echo Could not create the Python environment. Try reinstalling Python from python.org.
pause
exit /b

:pipfail
echo Library install failed. Check your internet connection and run START.bat again.
pause
exit /b

:end
pause
