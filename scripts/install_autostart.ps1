# Install SysMind to run at Windows login (24/7 PA)
$ProjectRoot = "F:\sys_mind agent"
$Bat = Join-Path $ProjectRoot "scripts\start_sysmind.bat"
$Startup = [Environment]::GetFolderPath("Startup")
$Shortcut = Join-Path $Startup "SysMind PA.lnk"

if (-not (Test-Path $Bat)) {
    Write-Error "Missing $Bat"
    exit 1
}

$Wsh = New-Object -ComObject WScript.Shell
$Sc = $Wsh.CreateShortcut($Shortcut)
$Sc.TargetPath = $Bat
$Sc.WorkingDirectory = $ProjectRoot
$Sc.WindowStyle = 7
$Sc.Description = "SysMind Personal AI Assistant (24/7)"
$Sc.Save()

Write-Host "Autostart installed: $Shortcut"
Write-Host "SysMind will start when you log in to Windows."
