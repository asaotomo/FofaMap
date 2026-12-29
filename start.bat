@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
pushd "%~dp0" || exit /b 1
if not exist "scripts\check_installation.py" goto :incomplete
if not exist "scripts\install_lifecycle.ps1" goto :incomplete
if not exist "scripts\register_command.py" goto :incomplete
if not exist "install.ps1" goto :incomplete
if not exist "pyproject.toml" goto :incomplete
if not exist "fofamap.py" goto :incomplete
if exist ".venv\.fofamap-preparing" goto :prepare
if not exist ".venv\Scripts\python.exe" goto :prepare
if not exist ".venv\Scripts\fofamap.exe" goto :prepare
".venv\Scripts\python.exe" -I "scripts\check_installation.py" --ready >nul 2>&1
if not errorlevel 1 goto :launch
:prepare
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File ".\install.ps1" -QuickStart 1>&2
if errorlevel 1 goto :failed
:launch
".venv\Scripts\python.exe" "fofamap.py" %*
set "FOFAMAP_START_EXIT=%ERRORLEVEL%"
goto :finish
:incomplete
echo Extract the entire FofaMap ZIP into a local folder before opening start.bat. 1>&2
:failed
set "FOFAMAP_START_EXIT=1"
:finish
popd
if not defined CI if "%~1"=="" pause
exit /b %FOFAMAP_START_EXIT%
