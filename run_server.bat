@echo off
echo 🌐 FATE Core Web Server
echo =======================

REM Verificar si existe el entorno virtual
if not exist "fate_env\Scripts\activate.bat" (
    echo ❌ Entorno virtual no encontrado
    echo    Ejecuta install.bat primero
    pause
    exit /b 1
)

REM Activar entorno virtual
call fate_env\Scripts\activate.bat

REM Verificar archivo .env
if not exist ".env" (
    echo ❌ Archivo .env no encontrado
    echo    Copia .env.example a .env y configura tu GOOGLE_API_KEY
    pause
    exit /b 1
)

REM Ejecutar el servidor
echo 🌐 Iniciando servidor web en http://localhost:5001
python api/fate_flask_server.py

pause