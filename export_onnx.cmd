@echo off
cd /d "%~dp0"
.venv\Scripts\python.exe -X utf8 export_onnx.py
pause
