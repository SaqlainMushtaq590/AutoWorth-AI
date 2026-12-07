@echo off
cd /d "%~dp0"
py -3.12 -m venv .venv || goto fail
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt || goto fail
.venv\Scripts\python.exe train_model.py || goto fail
.venv\Scripts\python.exe test_model.py || goto fail
echo Setup complete. Run run_app.bat.
pause
exit /b 0
:fail
echo Setup failed. Read the error above.
pause
exit /b 1
