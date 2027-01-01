@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0\.."

set "VERSION=%~1"
if "%VERSION%"=="" set "VERSION=1.1.0"

echo ============================================================
echo   Building anime_all v%VERSION% (Desktop GUI + Setup + Portable)
echo ============================================================

python -m pip install --upgrade pip pyinstaller telethon pillow pysocks
if errorlevel 1 exit /b 1

if not exist build_stage mkdir build_stage
if not exist release_bin mkdir release_bin
if not exist release_out mkdir release_out
if not exist portable_pkg mkdir portable_pkg
if not exist scripts_pkg mkdir scripts_pkg

echo.
echo [1/4] Building Web UI static bundle (dist\) ...
call npm install --no-audit --no-fund --legacy-peer-deps
if errorlevel 1 exit /b 1
call npm run build
if errorlevel 1 exit /b 1

copy /Y "public\assets\aistudio\anime_all_4cd1b0bc.py" "build_stage\anime_all.py" >nul
copy /Y "public\assets\aistudio\rename_episodes_45d13645.py" "build_stage\rename_episodes.py" >nul
python -c "from pathlib import Path; from PIL import Image; p=Path('public/assets/aistudio/logo_cb2f2fc5.png'); p.is_file() and Image.open(p).convert('RGBA').save('build_stage/app_icon.ico', format='ICO', sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)])"

(
  echo @echo off
  echo chcp 65001 ^>nul
  echo cd /d "%%~dp0"
  echo echo === anime_all AUTOPILOT - PREVIEW ONLY ===
  echo if exist "anime_all-CLI.exe" ^(anime_all-CLI.exe autopilot^) else if exist "anime_all.exe" ^(anime_all.exe autopilot^) else ^(python anime_all.py autopilot^)
  echo pause
) > "build_stage\run_autopilot_preview.bat"

(
  echo @echo off
  echo chcp 65001 ^>nul
  echo cd /d "%%~dp0"
  echo echo === anime_all AUTOPILOT - REAL RUN (--go^) ===
  echo choice /C YN /M "Continue?"
  echo if errorlevel 2 exit /b 0
  echo if exist "anime_all-CLI.exe" ^(anime_all-CLI.exe autopilot --go^) else if exist "anime_all.exe" ^(anime_all.exe autopilot --go^) else ^(python anime_all.py autopilot --go^)
  echo pause
) > "build_stage\run_autopilot_go.bat"

echo.
echo [2/4] Building windowed GUI EXE (no terminal!) + CLI fallback EXEs ...
pyinstaller --onefile --noconsole --clean --noconfirm --name anime_all-GUI --distpath release_bin ^
  --icon=build_stage\app_icon.ico ^
  --paths build_stage ^
  --add-data "dist;dist" ^
  --add-data "build_stage\anime_all.py;scripts_src" ^
  --add-data "build_stage\rename_episodes.py;scripts_src" ^
  --hidden-import=anime_all ^
  --hidden-import=rename_episodes ^
  --hidden-import=filecmp ^
  --hidden-import=csv ^
  --hidden-import=ctypes ^
  --hidden-import=difflib ^
  --hidden-import=hashlib ^
  --hidden-import=html ^
  --hidden-import=io ^
  --hidden-import=unicodedata ^
  --hidden-import=urllib.request ^
  --hidden-import=urllib.parse ^
  --hidden-import=urllib.error ^
  --hidden-import=argparse ^
  --hidden-import=dataclasses ^
  --hidden-import=datetime ^
  --hidden-import=uuid ^
  --hidden-import=telethon ^
  --hidden-import=telethon.sync ^
  --hidden-import=telethon.tl.types ^
  --hidden-import=telethon.tl.functions.channels ^
  --hidden-import=telethon.errors ^
  --hidden-import=PIL ^
  --hidden-import=PIL.Image ^
  --hidden-import=socks ^
  --hidden-import=tkinter ^
  --hidden-import=tkinter.filedialog ^
  --hidden-import=tkinter.messagebox ^
  --hidden-import=tkinter.ttk ^
  --collect-submodules=telethon ^
  desktop_app.py
if errorlevel 1 exit /b 1

pyinstaller --onefile --clean --noconfirm --name anime_all --distpath release_bin ^
  --hidden-import=telethon ^
  --hidden-import=telethon.sync ^
  --hidden-import=telethon.tl.types ^
  --hidden-import=telethon.tl.functions.channels ^
  --hidden-import=telethon.errors ^
  --hidden-import=PIL ^
  --hidden-import=PIL.Image ^
  --hidden-import=socks ^
  --collect-submodules=telethon ^
  build_stage\anime_all.py
if errorlevel 1 exit /b 1

pyinstaller --onefile --clean --noconfirm --name rename_episodes --distpath release_bin ^
  build_stage\rename_episodes.py
if errorlevel 1 exit /b 1

echo.
echo [3/4] Packing Portable GUI EXE, Portable ZIP, Scripts ZIP, and WebUI ZIP ...
del /Q "portable_pkg\*" 2>nul
del /Q "scripts_pkg\*" 2>nul

copy /Y "release_bin\anime_all-GUI.exe" "release_out\anime_all-GUI-portable.exe" >nul

copy /Y "release_bin\anime_all-GUI.exe" "portable_pkg\anime_all-GUI.exe" >nul
copy /Y "release_bin\anime_all.exe" "portable_pkg\anime_all-CLI.exe" >nul
copy /Y "release_bin\rename_episodes.exe" "portable_pkg\rename_episodes.exe" >nul
copy /Y "build_stage\run_autopilot_preview.bat" "portable_pkg\" >nul
copy /Y "build_stage\run_autopilot_go.bat" "portable_pkg\" >nul
copy /Y "README.md" "portable_pkg\" >nul
copy /Y "RELEASE_NOTES.md" "portable_pkg\" >nul
powershell -NoProfile -Command "Compress-Archive -Path 'portable_pkg\*' -DestinationPath 'release_out\anime_all-Portable-win64.zip' -Force"
if errorlevel 1 exit /b 1

copy /Y "build_stage\anime_all.py" "scripts_pkg\" >nul
copy /Y "build_stage\rename_episodes.py" "scripts_pkg\" >nul
copy /Y "build_stage\run_autopilot_preview.bat" "scripts_pkg\" >nul
copy /Y "build_stage\run_autopilot_go.bat" "scripts_pkg\" >nul
copy /Y "README.md" "scripts_pkg\" >nul
powershell -NoProfile -Command "Compress-Archive -Path 'scripts_pkg\*' -DestinationPath 'release_out\anime_all-Scripts.zip' -Force"
if errorlevel 1 exit /b 1

if exist "dist" powershell -NoProfile -Command "Compress-Archive -Path 'dist\*' -DestinationPath 'release_out\anime_all-WebUI-dist.zip' -Force"
if errorlevel 1 exit /b 1

echo.
echo [4/4] Building Windows Setup Installer (Inno Setup) ...
where iscc >nul 2>nul
if %errorlevel%==0 (
  iscc "/DMyAppVersion=%VERSION%" "installer\anime_all.iss"
  if errorlevel 1 exit /b 1
) else if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" (
  "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" "/DMyAppVersion=%VERSION%" "installer\anime_all.iss"
  if errorlevel 1 exit /b 1
) else (
  echo [WARN] Inno Setup (ISCC.exe) not found. Portable GUI EXE and ZIPs are ready in release_out\.
)

echo.
echo Done! Release files are in: %cd%\release_out
pause
