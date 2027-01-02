@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0\.."

echo ==================================================
echo   مدیریت هوشمند آرشیو انیمه و مانهوا (PySide6 Glass)
echo ==================================================
echo.
echo [1] نصب پیش‌نیازها (PySide6 و بسته‌های پیشنهادی)
echo [2] اجرای برنامه دسکتاپ شیشه‌ای
echo [3] ساخت فایل EXE ویندوز (بدون پنجره CMD)
echo.
set /p CHOICE="یک گزینه را انتخاب کنید (1-3): "

if "%CHOICE%"=="1" goto INSTALL
if "%CHOICE%"=="2" goto RUN
if "%CHOICE%"=="3" goto BUILD
goto END

:INSTALL
echo.
echo در حال نصب PySide6...
python -m pip install --upgrade pip
python -m pip install PySide6
echo.
echo نصب اختیاری بسته‌های تلگرام و کاور (telethon, Pillow, PySocks)...
python -m pip install telethon Pillow PySocks
echo.
echo انجام شد! اکنون می‌توانید گزینه 2 را بزنید.
pause
goto END

:RUN
where pythonw >nul 2>&1
if %ERRORLEVEL%==0 (
    start "" pythonw desktop_app_qt.py
) else (
    python desktop_app_qt.py
)
goto END

:BUILD
echo.
echo در حال نصب PyInstaller...
python -m pip install PyInstaller PySide6
echo در حال ساخت فایل اجرایی بدون پنجره CMD...
pyinstaller --noconfirm --clean --noconsole --name "SmartMediaArchiveManager" ^
  --add-data "scripts;scripts" ^
  --add-data "qt_gui;qt_gui" ^
  --add-data "public\assets\aistudio\logo_cb2f2fc5.png;public\assets\aistudio" ^
  desktop_app_qt.py
echo.
echo فایل خروجی در پوشه dist\SmartMediaArchiveManager ساخته شد.
pause

:END
endlocal
