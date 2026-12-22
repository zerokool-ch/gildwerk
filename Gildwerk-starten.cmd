@echo off
setlocal
title Gildwerk-Portal
rem Doppelklicken: startet dein Gildwerk-Portal und oeffnet den Browser. / Double-click: starts your Gildwerk portal and opens the browser.
cd /d "%~dp0"
if exist "%~dp0standalone\gildwerk_portal.py" goto :da
echo.
echo   Bitte zuerst das ZIP entpacken: Rechtsklick auf die ZIP-Datei, "Alle extrahieren".
echo   Please unpack the ZIP first: right-click the ZIP file, "Extract all".
pause
exit /b 1

:da
set "PY="
call :suche
if defined PY goto :start
echo.
echo   Python fehlt noch auf diesem Rechner. Das ist ein kostenloses Hilfsprogramm, das Gildwerk braucht.
echo   Python is not installed yet. It is a free helper program that Gildwerk needs.
echo.
choice /c JYN /n /m "  Jetzt installieren? / Install it now?   [J] Ja  [Y] Yes  [N] Nein/No "
if errorlevel 3 goto :kein_python
winget install --id Python.Python.3.13 -e --scope user
call :suche
if defined PY goto :start
:kein_python
echo.
echo   Python: https://www.python.org/downloads/
echo   Danach diese Datei nochmals doppelklicken. / Then double-click this file again.
pause
exit /b 1

:start
"%PY%" -I -c "import tkinter" 2>nul
if errorlevel 1 goto :text
for %%F in ("%PY%") do set "PYW=%%~dpFpythonw.exe"
if not exist "%PYW%" set "PYW=%PY%"
start "" "%PYW%" "%~dp0standalone\gildwerk_portal.py"
exit /b 0
:text
"%PY%" "%~dp0standalone\gildwerk_portal.py" --text
pause
exit /b 0

:suche
for /f "delims=" %%P in ('py -3 -I -c "import sys;sys.version_info[1] in range(10) or print(sys.executable)" 2^>nul') do if not defined PY set "PY=%%P"
for /f "delims=" %%P in ('python -I -c "import sys;sys.version_info[1] in range(10) or print(sys.executable)" 2^>nul') do if not defined PY set "PY=%%P"
for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python31*") do if not defined PY if exist "%%D\python.exe" set "PY=%%D\python.exe"
exit /b 0
