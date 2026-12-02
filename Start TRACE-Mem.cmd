@echo off
cd /d "%~dp0"
where python >nul 2>&1 || (echo Install Python 3.11 or newer and enable PATH. & pause & exit /b 1)
python -c "import sys,sqlite3;sys.exit(0 if sys.version_info >= (3,11) and hasattr(sqlite3.Connection, 'serialize') else 1)" || (echo Use Python 3.11 or newer with SQLite serialization. & pause & exit /b 1)
if exist ".rc-env\Scripts\python.exe" (
  ".rc-env\Scripts\python.exe" -m trace_mem.release %*
) else (
  python -m trace_mem.release %*
)
if errorlevel 1 pause
