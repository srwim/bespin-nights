@echo off
setlocal
cd /d "%~dp0"
echo Bespin Nights - simulated status and patch test only
echo In Launchpad, choose Add server and paste any of the addresses below
if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" (
  "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" lab.py
) else (
  py -3 lab.py
)
if errorlevel 1 pause
