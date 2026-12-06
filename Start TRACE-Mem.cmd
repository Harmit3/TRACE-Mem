@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "desk_python=python"
if exist ".rc-env\Scripts\python.exe" set "desk_python=.rc-env\Scripts\python.exe"

"%desk_python%" -c "import sys,sqlite3;sys.exit(0 if sys.version_info >= (3,11) and all(hasattr(sqlite3.Connection, name) for name in ('serialize','deserialize')) else 1)" >nul 2>&1
if errorlevel 1 (
  echo Could not use "%desk_python%". The desk needs Python 3.11 or newer with SQLite serialization.
  echo Install 64-bit Python 3.14 with PATH enabled or repair the project .rc-env environment.
  pause
  exit /b 1
)

"%desk_python%" -m trace_mem.release %*
set "desk_status=%errorlevel%"
if not "%desk_status%"=="0" pause
exit /b %desk_status%
