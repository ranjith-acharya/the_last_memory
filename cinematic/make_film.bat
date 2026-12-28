@echo off
rem Example: make_film.bat prologue --height 720
cd /d "%~dp0"
.venv\Scripts\python make.py %*
