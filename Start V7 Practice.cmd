@echo off
cd /d "%~dp0"
where python >nul 2>&1 || (echo Install Python 3.11 or later and enable PATH. & pause & exit /b 1)
where ollama >nul 2>&1 || echo Install and start Ollama to run local model questions.
python -m trace_mem.memory_lab --v6
if errorlevel 1 pause
