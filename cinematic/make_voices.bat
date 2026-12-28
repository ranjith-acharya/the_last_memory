@echo off
rem Example: make_voices.bat prologue          or: make_voices.bat prologue --only fox_5,edge_4
cd /d "%~dp0"
.venv\Scripts\python -m sound_tools.cast %1 || exit /b 1
.venv_voice\Scripts\python -m sound_tools.actors %*
