@echo off
echo Starting VCF Viewer...
cd /d "%~dp0"
pip install -r requirements.txt
streamlit run app.py
pause
