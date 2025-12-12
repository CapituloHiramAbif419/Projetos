@echo off
echo ==========================================
echo      INICIANDO ALMOCO MINEIRO APP
echo ==========================================

REM Verifica se o Python esta instalado
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ========================================================
    echo  ERRO FATAL: PYTHON NAO ENCONTRADO!
    echo ========================================================
    echo.
    echo  O script nao consegue baixar o Python sozinho.
    echo  Vou abrir o site para voce baixar e instalar.
    echo.
    echo  IMPORTANTE: Na instalacao, marque "Add Python to PATH"
    echo.
    timeout /t 5
    start https://www.python.org/downloads/
    exit /b
)

REM Cria o ambiente virtual se nao existir
if not exist .venv (
    echo Criando ambiente virtual...
    python -m venv .venv
)

REM Ativa o ambiente virtual
call .venv\Scripts\activate

REM Instala dependencias
echo Verificando dependencias...
pip install -r requirements.txt >nul 2>&1

REM Abre o navegador
echo Abrindo o sistema no navegador...
start http://127.0.0.1:8000

REM Inicia o servidor
echo Iniciando o servidor...
echo Pressione CTRL+C para parar o servidor.
uvicorn main:app --reload

pause
