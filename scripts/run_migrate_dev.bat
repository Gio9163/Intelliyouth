@echo off
REM Set temporary env var for this process and run migrations against intelliyouth_dev
set "INTELLIYOUTH_DB_NAME=intelliyouth_dev"
python manage.py migrate --noinput
IF %ERRORLEVEL% NEQ 0 EXIT /B %ERRORLEVEL%
