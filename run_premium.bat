@echo off
REM Run the Premium Budget Manager bound to 0.0.0.0 for network access
SETLOCAL

if "%~1"=="" (
  set PORT=8501
) else (
  set PORT=%~1
)

echo Starting Premium Budget Manager on 0.0.0.0:%PORT% ...

if exist "%~dp0venv\Scripts\activate.bat" (
  echo Activating local virtualenv...
  call "%~dp0venv\Scripts\activate.bat"
)

streamlit run "%~dp0premium_app.py" --server.address 0.0.0.0 --server.port %PORT%

echo App exited. Press any key to close...
pause >nul

ENDLOCAL
