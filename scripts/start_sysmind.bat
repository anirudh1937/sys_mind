@echo off
cd /d "F:\sys_mind agent"
where ollama >nul 2>&1 && start "" /MIN cmd /c "ollama serve"
if exist "%LOCALAPPDATA%\Programs\Ollama\ollama.exe" (
  start "" /MIN "%LOCALAPPDATA%\Programs\Ollama\ollama.exe" serve
)
timeout /t 3 /nobreak >nul
start "" /B "venv\Scripts\pythonw.exe" app.py
