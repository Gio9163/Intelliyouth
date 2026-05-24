@echo off
REM =============================================================================
REM IntelliYouth System Setup and Launch Script
REM =============================================================================
REM This script activates the virtual environment and performs all launch checks
REM =============================================================================

setlocal enabledelayedexpansion

cd /d "%~dp0"
echo.
echo ================================
echo IntelliYouth System Launcher
echo ================================
echo.

REM Activate virtual environment
echo Activating virtual environment...
call .\.venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    exit /b 1
)
echo ✓ Virtual environment activated
echo.

REM Check Django installation
echo Checking Django installation...
python -c "import django; print('✓ Django', django.get_version(), 'is installed')"
if errorlevel 1 (
    echo ERROR: Django not found
    exit /b 1
)
echo.

REM Run system check
echo Running Django system checks...
python manage.py check
if errorlevel 1 (
    echo WARNING: Some checks failed, but continuing...
)
echo.

REM Select database mode
set /p DB_MODE=Use MySQL for the application database? (Y/n):
if /i "%DB_MODE%"=="N" goto USE_SQLITE
if /i "%DB_MODE%"=="NO" goto USE_SQLITE
if "%DB_MODE%"=="" goto USE_MYSQL

:USE_MYSQL
set /p MYSQL_HOST=MySQL host [127.0.0.1]:
set /p MYSQL_PORT=MySQL port [3306]:
set /p MYSQL_DB=Database name [intelliyouth_db1]:
set /p MYSQL_USER=MySQL user [root]:
set /p MYSQL_PASSWORD=MySQL password [leave blank for none]:

if "%MYSQL_HOST%"=="" set MYSQL_HOST=127.0.0.1
if "%MYSQL_PORT%"=="" set MYSQL_PORT=3306
if "%MYSQL_DB%"=="" set MYSQL_DB=intelliyouth_db1
if "%MYSQL_USER%"=="" set MYSQL_USER=root

set INTELLIYOUTH_USE_SQLITE=0
set INTELLIYOUTH_DB_ENGINE=django.db.backends.mysql
set INTELLIYOUTH_DB_NAME=%MYSQL_DB%
set INTELLIYOUTH_DB_USER=%MYSQL_USER%
set INTELLIYOUTH_DB_PASSWORD=%MYSQL_PASSWORD%
set INTELLIYOUTH_DB_HOST=%MYSQL_HOST%
set INTELLIYOUTH_DB_PORT=%MYSQL_PORT%

echo.
echo Using MySQL database: %MYSQL_DB% @ %MYSQL_HOST%:%MYSQL_PORT%
echo.
call :find_mysql_executable
if errorlevel 1 (
    echo ERROR: MySQL executable not found. Install MySQL client or add it to PATH.
    exit /b 1
)

echo Creating database if it does not exist...
if "%MYSQL_PASSWORD%"=="" (
    "%MYSQL_BIN%" -h %MYSQL_HOST% -P %MYSQL_PORT% -u %MYSQL_USER% -e "CREATE DATABASE IF NOT EXISTS `%MYSQL_DB%` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
) else (
    "%MYSQL_BIN%" -h %MYSQL_HOST% -P %MYSQL_PORT% -u %MYSQL_USER% -p%MYSQL_PASSWORD% -e "CREATE DATABASE IF NOT EXISTS `%MYSQL_DB%` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
)
if errorlevel 1 (
    echo WARNING: Database creation command failed. Please create the database manually if needed.
    echo NOTE: Access denied usually means the MySQL credentials are wrong.
    echo If you are using the root account with no password, leave the MySQL password blank.
)
goto AFTER_DB_SELECTION

:USE_SQLITE
set INTELLIYOUTH_USE_SQLITE=1
set INTELLIYOUTH_DB_ENGINE=django.db.backends.sqlite3
set INTELLIYOUTH_DB_NAME=%CD%\db.sqlite3
echo SQLite fallback selected. Database file: %INTELLIYOUTH_DB_NAME%
goto AFTER_DB_SELECTION

:AFTER_DB_SELECTION

echo Current migration status:
echo ========================
python manage.py showmigrations core
echo.

REM Show migration plan
echo Migration plan:
echo ===============
python manage.py migrate --plan
echo.

REM Apply migrations
echo.
echo Applying migrations to database...
python manage.py migrate
if errorlevel 1 (
    echo ERROR: Migration failed!
    echo Make sure MySQL is running and database '%INTELLIYOUTH_DB_NAME%' exists.
    exit /b 1
)
echo ✓ Migrations applied successfully
echo.

REM Final verification
echo Final migration status:
echo ======================
python manage.py showmigrations core
echo.

echo.
echo ================================
echo ✓ SYSTEM READY TO LAUNCH
echo ================================
echo.
echo To start the development server, run:
echo   python manage.py runserver
echo.
echo Then access the app at: http://127.0.0.1:8000
echo.
pause

:find_mysql_executable
where mysql >nul 2>nul
if %errorlevel%==0 (
    set MYSQL_BIN=mysql
    exit /b 0
)
if exist "%PROGRAMFILES%\xampp\mysql\bin\mysql.exe" (
    set MYSQL_BIN=%PROGRAMFILES%\xampp\mysql\bin\mysql.exe
    exit /b 0
)
if exist "C:\xampp\mysql\bin\mysql.exe" (
    set MYSQL_BIN=C:\xampp\mysql\bin\mysql.exe
    exit /b 0
)
exit /b 1
