@echo off
setlocal
title Gildwerk
rem Startdatei aus dem Portal: verbindet diesen Rechner mit deinem Projekt.
rem Start file from the portal: connects this computer to your project.
rem Sie enthaelt nur einen Einmal-Code (30 Minuten), keinen Schluessel. / One-time code only (30 minutes), no key.
set "GW_URL=@URL@"
set "GW_CODE=@CODE@"
set "GW_PROJEKT=@PROJEKT@"
set "GILDWERK_LANG=@SPRACHE@"
set "GW_ZIEL=%USERPROFILE%\.gildwerk\werkzeuge"
cd /d "%USERPROFILE%"
set "PY="
call :suche
if defined PY goto :laden

echo.
if "%GILDWERK_LANG%"=="en" goto :frage_en
echo   Python fehlt noch auf diesem Rechner. Das ist ein kostenloses Hilfsprogramm, das Gildwerk braucht.
choice /c JN /n /m "  Jetzt installieren? [J] Ja  [N] Nein "
goto :antwort
:frage_en
echo   Python is not installed yet. It is a free helper program that Gildwerk needs.
choice /c YN /n /m "  Install it now? [Y] Yes  [N] No "
:antwort
if errorlevel 2 goto :kein_python
winget install --id Python.Python.3.13 -e --scope user
call :suche
if defined PY goto :laden
:kein_python
echo.
echo   Python: https://www.python.org/downloads/
echo   Danach diese Datei nochmals doppelklicken. / Then double-click this file again.
pause
exit /b 1

:laden
echo   Gildwerk ...
"%PY%" -I -c "import io,os,urllib.request as u,zipfile as z;e=os.environ;q=u.Request(e['GW_URL']+'/api/pc/werkzeuge.zip',headers={'X-Gw-Code':e['GW_CODE'],'X-K9-Project':e['GW_PROJEKT'],'User-Agent':'Gildwerk-Helfer'});d=u.urlopen(q,timeout=60).read();os.makedirs(e['GW_ZIEL'],exist_ok=True);z.ZipFile(io.BytesIO(d)).extractall(e['GW_ZIEL'])" 2>nul
if not errorlevel 1 goto :start
if exist "%GW_ZIEL%\gildwerk_helfer.py" goto :start
echo.
echo   Das Portal ist nicht erreichbar, oder diese Datei ist abgelaufen. Hol dir im Portal eine neue.
echo   The portal cannot be reached, or this file has expired. Get a new one in the portal.
pause
exit /b 1

:start
"%PY%" -I -c "import tkinter" 2>nul
if errorlevel 1 goto :text
for %%F in ("%PY%") do set "PYW=%%~dpFpythonw.exe"
if not exist "%PYW%" set "PYW=%PY%"
start "" "%PYW%" "%GW_ZIEL%\gildwerk_helfer.py"
exit /b 0
:text
"%PY%" "%GW_ZIEL%\gildwerk_helfer.py" --text
pause
exit /b 0

:suche
for /f "delims=" %%P in ('py -3 -I -c "import sys;sys.version_info[1] in range(9) or print(sys.executable)" 2^>nul') do if not defined PY set "PY=%%P"
for /f "delims=" %%P in ('python -I -c "import sys;sys.version_info[1] in range(9) or print(sys.executable)" 2^>nul') do if not defined PY set "PY=%%P"
for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do if not defined PY if exist "%%D\python.exe" set "PY=%%D\python.exe"
exit /b 0
