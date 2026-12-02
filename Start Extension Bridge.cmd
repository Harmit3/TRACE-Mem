@echo off
cd /d "%~dp0"
where python >nul 2>nul || (echo Install Python 3.14 and add it to PATH. & pause & exit /b 1)
set "PRACTICE_PY=%LOCALAPPDATA%\TRACE-Mem-Extension\venv\Scripts\python.exe"
if not exist "%PRACTICE_PY%" (
  python -m venv "%LOCALAPPDATA%\TRACE-Mem-Extension\venv" || (pause & exit /b 1)
)
"%PRACTICE_PY%" -c "import mcp.server" >nul 2>nul || "%PRACTICE_PY%" -m pip install -r requirements-mcp.txt
if errorlevel 1 (pause & exit /b 1)
"%PRACTICE_PY%" -m trace_mem.shared_bridge %*
if errorlevel 1 pause
