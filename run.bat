@echo off
cd /d "%~dp0"
echo Astra Bank - dang khoi dong...
py -3.12 -m pip install -q -r requirements.txt 2>nul
if errorlevel 1 (
  py -3.13 -m pip install -q -r requirements.txt 2>nul
  py -3.13 main.py
) else (
  py -3.12 main.py
)
if errorlevel 1 pause
