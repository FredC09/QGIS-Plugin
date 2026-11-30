@echo off
py -m PyInstaller --noconfirm --onedir --windowed --clean --icon=images/logo.png --collect-all=mysql.connector Aquifer_energy_app.py
xcopy "images" "dist\Aquifer_energy_app\images" /E /I /Y
pause