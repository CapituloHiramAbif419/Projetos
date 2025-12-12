@echo off
echo ========================================================
echo   INICIANDO MODO REDE LOCAL (ACESSO WIFI)
echo ========================================================

REM Verifica Python
python --version >nul 2>&1
if %errorlevel% neq 0 goto instalar_python
goto iniciar_sistema

:instalar_python
echo ========================================================
echo  PYTHON NAO ENCONTRADO!
echo ========================================================
echo.
echo  O script vai baixar o instalador do Python para voce.
echo.
echo  >>> IMPORTANTE: Quando o instalador abrir: <<<
echo  >>> MARQUE A OPCAO "Add Python.exe to PATH" <<<
echo.
echo  Baixando Python 3.11...
powershell -Command "Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe' -OutFile 'python_installer.exe'"

echo.
echo  Iniciando instalacao...
start /wait python_installer.exe

echo.
echo  Instalacao concluida? Pressione qualquer tecla para tentar rodar de novo...
pause
del python_installer.exe
goto iniciar_sistema

:iniciar_sistema
echo.
REM Tenta detectar o IP salvando em arquivo (Metodo mais seguro contra falhas)
powershell -Command "([System.Net.Dns]::GetHostAddresses([System.Net.Dns]::GetHostName()) | Where-Object AddressFamily -eq InterNetwork | Select-Object -First 1).IPAddressToString" > ip.txt
set /p IP=<ip.txt
del ip.txt

echo ========================================================
echo  SEU SISTEMA ESTA PRONTO!
echo ========================================================
if "%IP%"=="" (
    echo  Nao conseguimos pegar o IP automaticamente.
    echo  Deseja tentar um desses abaixo?
    ipconfig | findstr "IPv4"
    echo  Use: http://[NUMERO]:8000
) else (
    echo.
    echo  ACESSE PELO CELULAR EM:
    echo  http://%IP%:8000
    echo.
)
echo ========================================================
echo.

REM Cria / Verifica venv
if not exist .venv (
    echo Criando ambiente virtual...
    python -m venv .venv
)

REM Ativa venv
call .venv\Scripts\activate

REM Instala dependencias se necessario
if not exist .venv\Lib\site-packages\fastapi (
   echo Instalando dependencias iniciais...
   pip install -r requirements.txt
)

REM Inicia servidor em 0.0.0.0 (todas as interfaces)
echo Iniciando servidor...
uvicorn main:app --host 0.0.0.0 --port 8000
pause
