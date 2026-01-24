@echo off
setlocal

if not exist venv (
  echo Criando ambiente virtual...
  python -m venv venv
)

call venv\Scripts\activate

if not exist venv\Scripts\python.exe (
  echo Nao foi possivel ativar o ambiente virtual.
  exit /b 1
)

echo Instalando dependencias...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo Iniciando a aplicacao Streamlit...
streamlit run app\app.py

endlocal
