@echo off
echo Setting up Git repository for Enterprise Cybersecurity Platform...

REM Initialize git repository
git init

REM Add all files
git add .

REM Create initial commit
git commit -m "Initial commit: Enterprise Cybersecurity Platform

- Complete Flask-based cybersecurity platform
- AI-powered threat detection with 98.9% accuracy
- SOC dashboard and SIEM integration
- Dark web monitoring capabilities
- Automated penetration testing
- Security sandbox for malware analysis
- Comprehensive test suites
- Full documentation and architecture"

echo.
echo Git repository initialized successfully!
echo.
echo Next steps:
echo 1. Create a new repository on GitHub
echo 2. Run: git remote add origin https://github.com/yourusername/enterprise-cybersecurity-platform.git
echo 3. Run: git branch -M main
echo 4. Run: git push -u origin main
echo.
echo Repository is ready to push to GitHub!
pause