@echo off
echo ==========================================
echo    Pushing SysMind to GitHub
echo ==========================================
echo.

cd /d "f:\sys_mind agent"

echo [1/7] Initializing git repository...
git init
echo.

echo [2/7] Adding remote origin...
git remote remove origin 2>nul
git remote add origin https://github.com/anirudh1937/sys_mind.git
echo.

echo [3/7] Checking git status...
git status
echo.

echo [4/7] Staging all files...
git add -A
echo.

echo [5/7] Creating initial commit...
git commit -m "Initial commit: SysMind - Personal AI System Monitor & Assistant"
echo.

echo [6/7] Setting branch to main...
git branch -M main
echo.

echo [7/7] Pushing to GitHub...
git push -u origin main
echo.

echo ==========================================
echo    Push complete! Check your repo at:
echo    https://github.com/anirudh1937/sys_mind
echo ==========================================
pause
