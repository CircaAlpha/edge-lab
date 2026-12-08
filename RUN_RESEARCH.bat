@echo off
title null-edge - run research
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run START.bat once first to set things up.
  pause
  exit /b
)
echo Running the research script with the settings in edge_lab_free.py ...
echo.
".venv\Scripts\python.exe" edge_lab_free.py
echo.
echo Done. Opening the output folder and the null-edge site.
echo Load output\prices.csv into the Research lab and output\trades.csv into the Trade lab.
start "" "%~dp0output"
start "" "%~dp0index.html"
pause
