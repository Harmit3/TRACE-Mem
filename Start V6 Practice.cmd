@echo off
cd /d "%~dp0"
python -m trace_mem.memory_lab --v6
if errorlevel 1 pause
