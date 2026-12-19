@echo off
rem Tests SyllabusIQ on this laptop, with the real model. Your own data is copied, never changed. Takes about ten minutes.
setlocal
title SyllabusIQ check
cd /d "%~dp0"
set PYTHONUTF8=1
for %%P in ("python" "py -3.11" "py -3") do (
  %%~P -c "import sys, pymupdf; sys.exit(sys.version_info < (3, 10))" >nul 2>nul && set "PY=%%~P" && goto run
)
for %%P in ("python" "py -3") do (
  %%~P -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>nul && set "PY=%%~P" && goto run
)
echo SyllabusIQ needs Python 3.10 or newer, and did not find it.
pause
exit /b 1

:run
%PY% app\tools\windows_check.py %*
timeout /t 20
