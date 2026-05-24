@echo off
REM Create a superuser in the intelliyouth_dev database
set "INTELLIYOUTH_DB_NAME=intelliyouth_dev"
set "INTELLIYOUTH_ADMIN_USER=admin"
set "INTELLIYOUTH_ADMIN_PASSWORD=admin123"
set "INTELLIYOUTH_ADMIN_EMAIL=admin@example.com"
python scripts\create_superuser.py
IF %ERRORLEVEL% NEQ 0 EXIT /B %ERRORLEVEL%
