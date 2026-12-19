@echo off
rem Starts SyllabusIQ and opens it in your browser. Close this window to stop it.
setlocal
title SyllabusIQ
cd /d "%~dp0app"
set PYTHONUTF8=1

rem First choice: a Python that can also read a PDF's contents page.
for %%P in ("python" "py -3.11" "py -3") do (
  %%~P -c "import sys, pymupdf; sys.exit(sys.version_info < (3, 10))" >nul 2>nul && set "PY=%%~P" && goto run
)
rem Otherwise any Python 3.10 or newer. Books still open, but you type their sections yourself.
for %%P in ("python" "py -3") do (
  %%~P -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>nul && set "PY=%%~P" && goto run
)
echo SyllabusIQ needs Python 3.10 or newer, and did not find it.
pause
exit /b 1

:run
%PY% -m syllabusiq %*
if errorlevel 1 pause
