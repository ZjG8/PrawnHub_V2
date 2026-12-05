@echo off
setlocal
cd /d "%~dp0"
set "TMP=%CD%\.tmp"
set "TEMP=%CD%\.tmp"
if not exist "%TMP%" mkdir "%TMP%"

where py >nul 2>nul
if errorlevel 1 (
  where python >nul 2>nul
  if errorlevel 1 (
    echo Python 3 was not found. Install Python 3.10 or later and retry.
    exit /b 1
  )
  set "PYTHON=python"
) else (
  set "PYTHON=py -3"
)

%PYTHON% -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)"
if errorlevel 1 (
  echo Python 3.10 or later is required.
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  %PYTHON% -m venv .venv
  if errorlevel 1 exit /b %errorlevel%
)
if not exist ".venv\Lib\site-packages\pip\__init__.py" (
  ".venv\Scripts\python.exe" -m ensurepip --upgrade
  if errorlevel 1 exit /b %errorlevel%
)

".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 exit /b %errorlevel%

if not exist "model\growth_rf.joblib" (
  ".venv\Scripts\python.exe" train_model.py
  if errorlevel 1 exit /b %errorlevel%
)
".venv\Scripts\python.exe" evaluate_model.py
if errorlevel 1 exit /b %errorlevel%
echo Opening Streamlit at http://localhost:8501
".venv\Scripts\python.exe" -m streamlit run main.py --server.address localhost --server.headless true
endlocal

