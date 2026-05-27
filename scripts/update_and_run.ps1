# Update dependencies, health check, start SysMind
Set-Location "F:\sys_mind agent"
& ".\venv\Scripts\python.exe" -m pip install -r requirements.txt -q
$ollama = "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe"
if (Test-Path $ollama) { Start-Process $ollama -ArgumentList "serve" -WindowStyle Hidden }
Start-Sleep -Seconds 2
& ".\venv\Scripts\python.exe" -c "from engine.bootstrap import run_full_bootstrap; print(run_full_bootstrap())"
Start-Process ".\venv\Scripts\pythonw.exe" -ArgumentList "app.py" -WorkingDirectory "F:\sys_mind agent"
Write-Host "SysMind started."
