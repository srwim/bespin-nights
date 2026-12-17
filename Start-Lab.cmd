@echo off
setlocal
cd /d "%~dp0"
echo Bespin Nights - simulated status and patch test only
echo In Launchpad, choose Add server and paste http://127.0.0.1:8787/server.json
if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" (
  "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" lab.py
) else (
  py -3 lab.py
)
if errorlevel 1 pause
