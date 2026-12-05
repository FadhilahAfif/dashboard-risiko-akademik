@echo off
cd /d "%~dp0"
if not exist ".venv-dashboard\Scripts\python.exe" (
  echo Lingkungan Python belum tersedia. Ikuti petunjuk pada README.md.
  pause
  exit /b 1
)
".venv-dashboard\Scripts\python.exe" -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
if errorlevel 1 pause
