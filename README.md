# 🎲 FATE Core AI Dungeon Master

Un sistema completo de juego de rol FATE Core potenciado por IA que actúa como Dungeon Master.

## 🚀 Instalación Rápida

### Opción 1: Instalación Automática (Windows)
```bash
# Ejecuta el instalador
install.bat
```

### Opción 2: Instalación Manual
```bash
# 1. Crear entorno virtual
python -m venv fate_env

# 2. Activar entorno virtual
fate_env\Scripts\activate.bat  # Windows
# source fate_env/bin/activate  # Linux/Mac

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar variables de entorno
copy .env.example .env
# Edita .env y agrega tu GOOGLE_API_KEY
```

## ⚙️ Configuración

1. **Obtén una API Key de Google Gemini:**
   - Ve a [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Crea una nueva API key
   - Cópiala al archivo `.env`

2. **Edita el archivo `.env`:**
```env
AI_PROVIDER=gemini
GOOGLE_API_KEY=tu_clave_api_aqui
```

## 🎮 Ejecución

### Modo Consola
```bash
# Windows
run_fate.bat

# Manual
fate_env\Scripts\activate.bat
python main_fate.py
```

### Modo Servidor Web
```bash
# Windows  
run_server.bat

# Manual
fate_env\Scripts\activate.bat
python api/fate_flask_server.py
```

## 📋 Dependencias Principales

- **google-generativeai**: IA Gemini para narrativa
- **flask + flask-cors**: Servidor web y API
- **chromadb**: Base de datos vectorial para RAG
- **gradio-client**: Generación de imágenes
- **pyyaml**: Procesamiento de manifiestos