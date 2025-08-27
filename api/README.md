# FATE Core API

## 🎭 Descripción

API RESTful para experiencias de juego de rol conversacionales basadas en FATE Core. Combina procesamiento de lenguaje natural, botones de sistema específicos y generación de imágenes AI.

## 🚀 Inicio Rápido

```bash
# Instalar dependencias
pip install flask flask-cors gradio_client pillow

# Ejecutar servidor
python fate_flask_server.py

# API disponible en: http://localhost:5001
```

## 📁 Estructura de Archivos

```
fate_game/api/
├── __init__.py                 # Módulo API
├── fate_api.py                 # Lógica principal de la API
├── fate_web_server.py          # Servidor web simple para testing
├── fate_flask_server.py        # Servidor Flask para producción
└── README.md                   # Este archivo
```

## 🎮 Botones del Sistema

La API implementa 4 botones específicos del sistema FATE:

- **5. Check character sheet** - `GET /api/fate/character`
- **6. Review situation** - `GET /api/fate/situation`  
- **7. Invoke an aspect** - `POST /api/fate/aspect`
- **0. Quit game** - `POST /api/fate/quit`

## 🎨 Generación de Imágenes

### Endpoints de Imágenes

- `POST /api/fate/image/character` - Retrato del personaje
- `POST /api/fate/image/scene` - Visualización de escena
- `POST /api/fate/image/aspect` - Visualización de aspecto

### Botones Mejorados con Imágenes

- `GET /api/fate/character/with-image` - Botón 5 + imagen
- `GET /api/fate/situation/with-image` - Botón 6 + imagen

## 📋 Endpoints Principales

### Flujo de Juego

1. **Iniciar**: `POST /api/fate/start`
2. **Interactuar**: `POST /api/fate/action`
3. **Usar Botones**: Endpoints específicos
4. **Terminar**: `POST /api/fate/quit`

### Ejemplo de Uso

```javascript
// Iniciar juego
const response = await fetch('/api/fate/start', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    character_name: 'Kael el Guerrero',
    character_concept: 'Espadachín Honorable'
  })
});

// Procesar acción
const actionResponse = await fetch('/api/fate/action', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    input: 'Miro alrededor de la taberna'
  })
});
```

## 🧪 Testing

```bash
# Test básico de la API
python ../../test_fate_api.py

# Test específico de imágenes
python ../../test_fate_images.py

# Test del servidor web
python fate_web_server.py
```

## 📊 Formato de Respuesta

Todas las respuestas siguen el formato estándar:

```json
{
  "success": boolean,
  "message": string,
  "data": object | null,
  "timestamp": string (ISO format)
}
```

## 🔧 Configuración

### Variables de Entorno

```bash
export FLASK_ENV=production
export FATE_API_HOST=0.0.0.0
export FATE_API_PORT=5001
```

### Dependencias

```txt
flask>=2.0.0
flask-cors>=3.0.0
gradio_client>=0.8.0
pillow>=9.0.0
```

## 📖 Documentación Completa

Ver: `../../docs/FATE_API_Documentation.md`

## 🎯 Características

- ✅ Interfaz conversacional con lenguaje natural
- ✅ 4 botones del sistema FATE específicos
- ✅ Generación de imágenes AI integrada
- ✅ Manejo de sesiones y estado del juego
- ✅ Integración con reglas FATE Core via RAG
- ✅ Respuestas JSON estructuradas
- ✅ CORS habilitado para frontend
- ✅ Health check endpoint

## 🚀 Despliegue

### Desarrollo
```bash
python fate_flask_server.py
```

### Producción
```bash
gunicorn -w 4 -b 0.0.0.0:5001 fate_flask_server:create_fate_app()
```

---

**¡Lista para integrar con tu frontend!** 🎮✨