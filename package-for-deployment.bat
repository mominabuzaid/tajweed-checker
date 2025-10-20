@echo off
echo ========================================
echo Packaging Tajweed API for Deployment
echo ========================================
echo.

REM Get the current directory
set SOURCE_DIR=%~dp0

REM Create a temporary directory for packaging
set TEMP_DIR=%SOURCE_DIR%deployment_package
if exist "%TEMP_DIR%" rmdir /s /q "%TEMP_DIR%"
mkdir "%TEMP_DIR%"

echo [1/5] Copying application files...
xcopy /E /I /Y "%SOURCE_DIR%app" "%TEMP_DIR%\app" >nul
xcopy /E /I /Y "%SOURCE_DIR%frontend" "%TEMP_DIR%\frontend" >nul

echo [2/5] Copying configuration files...
copy "%SOURCE_DIR%main.py" "%TEMP_DIR%\" >nul
copy "%SOURCE_DIR%seed_characters.py" "%TEMP_DIR%\" >nul
copy "%SOURCE_DIR%requirements.txt" "%TEMP_DIR%\" >nul
copy "%SOURCE_DIR%.env.example" "%TEMP_DIR%\" >nul
copy "%SOURCE_DIR%.gitignore" "%TEMP_DIR%\" >nul

echo [3/5] Copying documentation...
copy "%SOURCE_DIR%*.md" "%TEMP_DIR%\" >nul

echo [4/5] Copying deployment scripts...
copy "%SOURCE_DIR%deploy.sh" "%TEMP_DIR%\" >nul
copy "%SOURCE_DIR%install-vps.sh" "%TEMP_DIR%\" >nul

echo [5/5] Creating uploads directory...
mkdir "%TEMP_DIR%\uploads"

echo.
echo ========================================
echo Package created at:
echo %TEMP_DIR%
echo ========================================
echo.
echo IMPORTANT: Don't forget to add your firebase-credentials.json manually!
echo.
echo Next steps:
echo 1. Copy firebase-credentials.json to: %TEMP_DIR%\
echo 2. Create a .env file or copy your configured .env
echo 3. Compress the deployment_package folder to ZIP
echo 4. Upload tajweed-api.zip to your VPS
echo.
pause
