@echo off
echo Installing dependencies...
pip install Flask==2.3.3 Flask-SQLAlchemy==3.0.5 Werkzeug==2.3.7 requests==2.31.0 psutil==5.9.5
echo.
echo Starting enhanced application...
python enhanced_app.py
pause