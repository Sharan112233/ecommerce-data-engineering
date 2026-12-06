
@echo off

cd /d C:\DataEngineering

call .venv\Scripts\activate.bat

set DBT_ENGINE_MANAGE_STATE=0

echo ========================================
echo Starting E-Commerce Data Pipeline
echo ========================================

python main.py

echo.
echo ========================================
echo Pipeline execution finished.
echo Check the logs folder for details.
echo ========================================

pause
