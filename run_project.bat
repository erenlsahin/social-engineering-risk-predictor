@echo off
cd /d "%~dp0"
title Sosyal Muhendislik Zafiyet Tahminleyicisi
color 0A

echo ==========================================================
echo       SOSYAL MUHENDISLIK TEZ PROJESI BASLATICI
echo ==========================================================
echo.
echo [*] Sistem gereksinimleri kontrol ediliyor...

:: Python kontrolü
python --version >nul 2>&1
if "%ERRORLEVEL%"=="0" (
    set "PY_CMD=python"
    goto HAS_PYTHON
)

py --version >nul 2>&1
if "%ERRORLEVEL%"=="0" (
    set "PY_CMD=py"
    goto HAS_PYTHON
)

python3 --version >nul 2>&1
if "%ERRORLEVEL%"=="0" (
    set "PY_CMD=python3"
    goto HAS_PYTHON
)

color 0E
echo [UYARI] Python yuklu degil veya sistem yoluna (PATH) eklenmemis.
echo.

set "INSTALL_CHOICE=n"
set /p "INSTALL_CHOICE=Python 3.11.9 sürümünü otomatik olarak kurmak ister misiniz? (y/n): "

if /i "%INSTALL_CHOICE%"=="y" goto DO_INSTALL
goto ABORT_INSTALL

:DO_INSTALL
echo.
echo [*] Python yukleyici indiriliyor... (Lutfen bekleyin)
curl -L -o python_installer.exe https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe

timeout /t 2 /nobreak >nul

if not exist "python_installer.exe" (
    color 0C
    echo [HATA] Indirme basarisiz oldu. Lutfen manuel olarak kurun.
    pause
    exit /b 1
)

echo [*] Python kuruluyor...
python_installer.exe /passive InstallAllUsers=0 PrependPath=1 Include_test=0

del python_installer.exe >nul 2>&1

echo.
color 0A
echo [BASARILI] Python kuruldu!
echo * Lutfen bu pencereyi kapatin ve "run_project.bat" dosyasini tekrar calistirin.
pause
exit /b 0

:ABORT_INSTALL
color 0C
echo.
echo [HATA] Python olmadan devam edilemez.
pause
exit /b 1

:HAS_PYTHON
color 0A
echo [*] Python bulundu (%PY_CMD%). Kutuphaneler kontrol ediliyor...

%PY_CMD% setup_check.py
if "%ERRORLEVEL%" neq "0" (
    color 0C
    echo.
    echo [HATA] Kurulum asamasinda bir sorun olustu.
    pause
    exit /b 1
)

:: Streamlit baslat
echo.
echo [*] Uygulama baslatiliyor...
echo ==========================================================
echo.
%PY_CMD% -m streamlit run app.py

if "%ERRORLEVEL%" neq "0" (
    color 0C
    echo.
    echo [HATA] Uygulama beklenmedik bir sekilde kapandi.
    pause
    exit /b 1
)
