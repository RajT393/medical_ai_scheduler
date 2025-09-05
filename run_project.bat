\
@echo off
setlocal enabledelayedexpansion

REM Create venv if not exists
if not exist .venv (
  python -m venv .venv
)

call .venv\Scripts\activate

pip install --upgrade pip
pip install -r requirements.txt

echo If needed, copy .env.example to .env and fill credentials.
python src\interface\gradio_app.py
