@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3.12 -m venv .venv || goto failed
    .venv\Scripts\python.exe -m pip install -r requirements.txt || goto failed
)
.venv\Scripts\python.exe -X utf8 make_dataset.py || goto failed
.venv\Scripts\python.exe -X utf8 train.py || goto failed
pause
exit /b 0
:failed
echo Failed. See README.md
pause
exit /b 1
