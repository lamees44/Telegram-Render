@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python launcher "py" not found. Install Python from python.org and try again.
  pause
  exit /b 1
)
if not exist .venv\Scripts\python.exe (
  py -m venv .venv
  if errorlevel 1 goto fail
)
if not exist .env copy .env.example .env >nul
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto fail
echo.
echo Open http://127.0.0.1:5000 in your browser.
echo To stop the server, press Ctrl+C.
.venv\Scripts\python.exe app.py
pause
exit /b 0
:fail
echo Setup failed. Check the error above.
pause
exit /b 1
