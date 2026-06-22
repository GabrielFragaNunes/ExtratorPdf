@echo off
setlocal

cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Ambiente virtual nao encontrado. Execute setup_and_run.bat primeiro.
    exit /b 1
)

call ".venv\Scripts\activate.bat"
python -m streamlit run app.py
