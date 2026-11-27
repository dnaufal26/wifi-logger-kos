@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Menyiapkan Python untuk pencatat Wi-Fi...
    py -3 -m venv .venv
    if errorlevel 1 goto gagal
)

if not exist ".venv\wifi-setup-v3.ok" (
    echo Instalasi pertama memerlukan internet.
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 goto gagal
    type nul > ".venv\wifi-setup-v3.ok"
)

".venv\Scripts\python.exe" mulai.py
if errorlevel 1 goto gagal
exit /b 0

:gagal
echo Aplikasi belum bisa dijalankan. Cek pesan di atas dan baca README.md.
pause
exit /b 1
