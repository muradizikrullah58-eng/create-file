@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0\.."

set "VERSION=%~1"
if "%VERSION%"=="" set "VERSION=1.0.0"

echo ======================================================
echo   Building anime_all v%VERSION% (Portable + Setup)
echo ======================================================

python -m pip install --upgrade pip pyinstaller telethon pillow pysocks
if errorlevel 1 exit /b 1

if not exist build_stage mkdir build_stage
if not exist release_bin mkdir release_bin
if not exist release_out mkdir release_out
if not exist portable_pkg mkdir portable_pkg
if not exist scripts_pkg mkdir scripts_pkg

copy /Y "public\assets\aistudio\anime_all_4cd1b0bc.py" "build_stage\anime_all.py" >nul
copy /Y "public\assets\aistudio\rename_episodes_45d13645.py" "build_stage\rename_episodes.py" >nul

(
  echo @echo off
  echo chcp 65001 ^>nul
  echo cd /d "%%~dp0"
  echo echo === anime_all AUTOPILOT - PREVIEW ONLY ===
  echo if exist "anime_all.exe" ^(anime_all.exe autopilot^) else ^(python anime_all.py autopilot^)
  echo pause
) > "build_stage\run_autopilot_preview.bat"

(
  echo @echo off
  echo chcp 65001 ^>nul
  echo cd /d "%%~dp0"
  echo echo === anime_all AUTOPILOT - REAL RUN (--go^) ===
  echo choice /C YN /M "Continue?"
  echo if errorlevel 2 exit /b 0
  echo if exist "anime_all.exe" ^(anime_all.exe autopilot --go^) else ^(python anime_all.py autopilot --go^)
  echo pause
) > "build_stage\run_autopilot_go.bat"

echo.
echo [1/4] Building Portable EXEs with PyInstaller ...
pyinstaller --onefile --clean --noconfirm --name anime_all --distpath release_bin ^
  --hidden-import=telethon --hidden-import=telethon.sync --hidden-import=telethon.tl.types ^
  --hidden-import=telethon.tl.functions.channels --hidden-import=telethon.errors ^
  --hidden-import=PIL --hidden-import=PIL.Image --hidden-import=socks ^
  --collect-submodules=telethon ^
  build_stage\anime_all.py
if errorlevel 1 exit /b 1

pyinstaller --onefile --clean --noconfirm --name rename_episodes --distpath release_bin ^
  build_stage\rename_episodes.py
if errorlevel 1 exit /b 1

echo.
echo [2/4] Packing Portable ZIP and Scripts ZIP ...
copy /Y "release_bin\anime_all.exe" "portable_pkg\" >nul
copy /Y "release_bin\rename_episodes.exe" "portable_pkg\" >nul
copy /Y "build_stage\run_autopilot_preview.bat" "portable_pkg\" >nul
copy /Y "build_stage\run_autopilot_go.bat" "portable_pkg\" >nul
copy /Y "README.md" "portable_pkg\" >nul
copy /Y "RELEASE_NOTES.md" "portable_pkg\" >nul
powershell -NoProfile -Command "Compress-Archive -Path 'portable_pkg\*' -DestinationPath 'release_out\anime_all-Portable-win64.zip' -Force"

copy /Y "release_bin\anime_all.exe" "release_out\anime_all-portable.exe" >nul
copy /Y "release_bin\rename_episodes.exe" "release_out\rename_episodes-portable.exe" >nul

copy /Y "build_stage\anime_all.py" "scripts_pkg\" >nul
copy /Y "build_stage\rename_episodes.py" "scripts_pkg\" >nul
copy /Y "build_stage\run_autopilot_preview.bat" "scripts_pkg\" >nul
copy /Y "build_stage\run_autopilot_go.bat" "scripts_pkg\" >nul
copy /Y "README.md" "scripts_pkg\" >nul
powershell -NoProfile -Command "Compress-Archive -Path 'scripts_pkg\*' -DestinationPath 'release_out\anime_all-Scripts.zip' -Force"

echo.
echo [3/4] Building Web UI static ZIP ...
call npm install --no-audit --no-fund --legacy-peer-deps
if errorlevel 1 exit /b 1
call npm run build
if errorlevel 1 exit /b 1
if exist "dist" powershell -NoProfile -Command "Compress-Archive -Path 'dist\*' -DestinationPath 'release_out\anime_all-WebUI-dist.zip' -Force"

echo.
echo [4/4] Building Windows Setup Installer (Inno Setup) ...
where iscc >nul 2>nul
if %errorlevel%==0 (
  iscc "/DMyAppVersion=%VERSION%" "installer\anime_all.iss"
) else if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" (
  "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" "/DMyAppVersion=%VERSION%" "installer\anime_all.iss"
) else (
  echo [WARN] Inno Setup (ISCC.exe) not found. Portable ZIP and EXEs are ready in release_out\.
)

echo.
echo Done! Release files are in: %cd%\release_out
pause
