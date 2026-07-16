@echo off
setlocal
cd /d "%~dp0"

echo Installing/updating build dependencies...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo Building Nebula Sentinel executable...
pyinstaller --onefile --windowed --name NebulaSentinel main.py

echo.
echo Build complete. Check the dist folder for NebulaSentinel.exe
pause
