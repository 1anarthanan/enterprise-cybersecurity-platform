@echo off
echo WORKING Enterprise Security Platform
echo ===================================
echo.
pip install Flask==2.3.3 Flask-SQLAlchemy==3.0.5 Werkzeug==2.3.7 requests==2.31.0 psutil==5.9.5
echo.
python working_enterprise.py
pause