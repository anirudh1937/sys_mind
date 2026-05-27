# Stop ALL SysMind instances, then start exactly ONE.
$ProjectRoot = "F:\sys_mind agent"
Set-Location $ProjectRoot

Write-Host "Stopping duplicate SysMind processes..."
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object {
        ($_.Name -eq "python.exe" -or $_.Name -eq "pythonw.exe") -and
        ($_.CommandLine -like "*sys_mind*app.py*")
    } |
    ForEach-Object {
        Write-Host "  kill PID $($_.ProcessId)"
        Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue
    }

Start-Sleep -Seconds 2

$ollama = "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe"
if (Test-Path $ollama) {
    Start-Process $ollama -ArgumentList "serve" -WindowStyle Hidden -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 2
}

Write-Host "Starting single SysMind terminal..."
Start-Process (Join-Path $ProjectRoot "venv\Scripts\pythonw.exe") `
    -ArgumentList "app.py" `
    -WorkingDirectory $ProjectRoot

Write-Host "Done. You should see ONE orange SM bot and one SYSMIND TERMINAL window."
