@echo off
setlocal

set PROJECT_DIR=%~dp0\..
pushd %PROJECT_DIR%

if not exist venv (
  echo Criando ambiente virtual...
  python -m venv venv
)

call venv\Scripts\activate

echo Instalando dependencias...
pip install -r requirements.txt

echo Iniciando Streamlit...
python -m streamlit run app/app.py

pause
popd
