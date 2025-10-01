@echo off
echo Web Traffic Analyzer Tool
echo ========================
echo.
echo Installing dependencies...
pip install -r requirements.txt
echo.
echo Starting application...
python app.py
pause