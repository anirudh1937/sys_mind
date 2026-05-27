@echo off
echo ==========================================
echo    Installing SysMind 24/7 Autostart
echo ==========================================
echo.

set "ProjectRoot=%~dp0"
:: Remove trailing backslash if present for cleaner paths
if "%ProjectRoot:~-1%"=="\" set "ProjectRoot=%ProjectRoot:~0,-1%"

set "BatPath=%ProjectRoot%\scripts\start_sysmind.bat"
set "ShortcutPath=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\SysMind PA.lnk"

:: Create a temporary VBScript to build the shortcut
echo Set oWS = WScript.CreateObject("WScript.Shell") > CreateShortcut.vbs
echo sLinkFile = "%ShortcutPath%" >> CreateShortcut.vbs
echo Set oLink = oWS.CreateShortcut(sLinkFile) >> CreateShortcut.vbs
echo oLink.TargetPath = "%BatPath%" >> CreateShortcut.vbs
echo oLink.WorkingDirectory = "%ProjectRoot%" >> CreateShortcut.vbs
echo oLink.WindowStyle = 7 >> CreateShortcut.vbs
echo oLink.Description = "SysMind Personal AI Assistant (24/7)" >> CreateShortcut.vbs
echo oLink.Save >> CreateShortcut.vbs

:: Run the script
cscript //nologo CreateShortcut.vbs

:: Clean up the temporary script
del CreateShortcut.vbs

echo.
echo Autostart installed at:
echo %ShortcutPath%
echo.
echo ==========================================
echo Done! SysMind will now start automatically
echo whenever you log into Windows.
echo ==========================================
pause
