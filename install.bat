@echo off
echo 🎲 FATE Core AI Dungeon Master - Instalación
echo ============================================

echo.
echo 1. Creando entorno virtual...
python -m venv fate_env
if errorlevel 1 (
    echo ❌ Error creando entorno virtual
    pause
    exit /b 1
)

echo.
echo 2. Activando entorno virtual...
call fate_env\Scripts\activate.bat

echo.
echo 3. Actualizando pip...
python -m pip install --upgrade pip

echo.
echo 4. Instalando dependencias...
pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ Error instalando dependencias
    pause
    exit /b 1
)

echo.
echo 5. Copiando archivo de configuración...
if not exist .env (
    copy .env.example .env
    echo ⚠️  IMPORTANTE: Edita el archivo .env y agrega tu GOOGLE_API_KEY
) else (
    echo ✅ Archivo .env ya existe
)

echo.
echo ✅ Instalación completada!
echo.
echo 📝 Próximos pasos:
echo    1. Edita el archivo .env y agrega tu GOOGLE_API_KEY
echo    2. Ejecuta: fate_env\Scripts\activate.bat
echo    3. Ejecuta: python main_fate.py
echo.
pause