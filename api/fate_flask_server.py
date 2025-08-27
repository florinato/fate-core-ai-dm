#!/usr/bin/env python3
"""
Flask server for FATE Game API
Production-ready server with CORS support for frontend integration
"""

# Standard library imports
import json
import os
import sys
from pathlib import Path

# Third-party imports
try:
    from flask import Flask, jsonify, request, send_from_directory
    from flask_cors import CORS
    FLASK_AVAILABLE = True
except ImportError:
    FLASK_AVAILABLE = False
    print("Flask not available. Install with: pip install flask flask-cors")

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

# Local imports
from ai.ai_factory import get_ai_provider
from ai.fate_narrator import FATENarrator
from api.fate_api import FATEGameAPI
from core.fate_engine import FATEEngine


def create_fate_app():
    """Create and configure Flask app for FATE Core"""
    if not FLASK_AVAILABLE:
        raise ImportError("Flask is required for web server")
    
    app = Flask(__name__)
    CORS(app)  # Enable CORS for frontend integration
    
    # Initialize FATE game API (it will auto-load the current world)
    fate_api = FATEGameAPI()
    
    # Initialize AI systems if available
    print("🎲 Initializing FATE Core systems for API...")
    try:
        # Initialize AI provider
        ai_provider = get_ai_provider()
        print("✅ AI Provider initialized")
        
        # Initialize narrator
        narrator = FATENarrator(ai_provider)
        print("✅ FATE Narrator initialized")
        
        # Initialize engine
        engine = FATEEngine()
        print("✅ FATE Engine initialized")
        
        # Store initialized systems in the API
        fate_api.ai_provider = ai_provider
        fate_api.narrator = narrator
        fate_api.engine = engine
        
        print("✅ FATE systems initialized successfully")
            
    except Exception as e:
        print(f"⚠️ Initialization warning: {e}")
        print("Using fallback mock data for API")
    
    @app.route('/api/fate/start', methods=['POST'])
    def start_fate_game():
        """Start a new FATE game session"""
        data = request.get_json() or {}
        character_name = data.get('character_name', 'Héroe')
        character_concept = data.get('character_concept')
        
        response = fate_api.start_new_game(character_name, character_concept)
        return jsonify(response.to_dict())
    
    @app.route('/api/fate/action', methods=['POST'])
    def process_fate_action():
        """Process natural language action in FATE"""
        data = request.get_json()
        if not data or 'input' not in data:
            return jsonify({
                'success': False,
                'message': 'Missing input in request'
            }), 400
        
        response = fate_api.process_natural_language_action(data['input'])
        return jsonify(response.to_dict())
    
    @app.route('/api/fate/character', methods=['GET'])
    def get_fate_character():
        """Button 5: Check FATE character sheet"""
        response = fate_api.check_character_sheet()
        return jsonify(response.to_dict())
    
    @app.route('/api/fate/situation', methods=['GET'])
    def get_fate_situation():
        """Button 6: Review FATE situation"""
        response = fate_api.review_situation()
        return jsonify(response.to_dict())
    
    @app.route('/api/fate/aspect', methods=['POST', 'GET'])
    def handle_fate_aspect():
        """Button 7: Handle FATE aspect invocation"""
        if request.method == 'POST':
            data = request.get_json() or {}
            aspect_name = data.get('aspect_name')
            response = fate_api.invoke_aspect(aspect_name)
        else:
            # GET request - return available aspects
            response = fate_api.invoke_aspect()
        
        return jsonify(response.to_dict())
    
    @app.route('/api/fate/quit', methods=['POST'])
    def quit_fate_game():
        """Button 0: Quit FATE game"""
        response = fate_api.quit_game()
        return jsonify(response.to_dict())
    
    @app.route('/api/fate/status', methods=['GET'])
    def get_fate_status():
        """Get current FATE game status"""
        response = fate_api.get_game_status()
        return jsonify(response.to_dict())
    
    @app.route('/api/fate/worlds', methods=['GET'])
    def list_worlds():
        """List available worlds"""
        response = fate_api.list_available_worlds()
        return jsonify(response.to_dict())
    
    @app.route('/api/fate/world/create', methods=['POST'])
    def create_world():
        """Create a new world"""
        data = request.get_json() or {}
        world_name = data.get('world_name', 'New World')
        world_concept = data.get('world_concept', 'A world of adventure')
        response = fate_api.create_new_world(world_name, world_concept)
        return jsonify(response.to_dict())
    
    @app.route('/api/fate/world/load', methods=['POST'])
    def load_world():
        """Load an existing world"""
        data = request.get_json() or {}
        world_path = data.get('world_path')
        if not world_path:
            return jsonify({
                'success': False,
                'message': 'Missing world_path in request'
            }), 400
        
        response = fate_api.load_existing_world(world_path)
        return jsonify(response.to_dict())
    
    @app.route('/api/fate/world/current', methods=['POST'])
    def load_current_world():
        """Load the current world"""
        response = fate_api.load_current_world()
        return jsonify(response.to_dict())
    
    # Image generation endpoints
    @app.route('/api/fate/image/character', methods=['POST'])
    def generate_character_image():
        """Generate character portrait"""
        response = fate_api.generate_character_portrait()
        return jsonify(response.to_dict())
    
    @app.route('/api/fate/image/scene', methods=['POST'])
    def generate_scene_image():
        """Generate scene visualization"""
        response = fate_api.generate_scene_visualization()
        return jsonify(response.to_dict())
    
    @app.route('/api/fate/image/aspect', methods=['POST'])
    def generate_aspect_image():
        """Generate aspect visualization"""
        data = request.get_json() or {}
        aspect_name = data.get('aspect_name')
        context = data.get('context', '')
        
        if not aspect_name:
            return jsonify({
                'success': False,
                'message': 'Missing aspect_name in request'
            }), 400
        
        response = fate_api.generate_aspect_visualization(aspect_name, context)
        return jsonify(response.to_dict())
    
    # Enhanced buttons with image generation
    @app.route('/api/fate/character/with-image', methods=['GET'])
    def get_character_with_image():
        """Button 5: Check character sheet with image generation"""
        response = fate_api.check_character_sheet(generate_image=True)
        return jsonify(response.to_dict())
    
    @app.route('/api/fate/situation/with-image', methods=['GET'])
    def get_situation_with_image():
        """Button 6: Review situation with image generation"""
        response = fate_api.review_situation(generate_image=True)
        return jsonify(response.to_dict())
    
    @app.route('/health', methods=['GET'])
    def health_check():
        """Health check endpoint"""
        return jsonify({
            'status': 'healthy',
            'service': 'FATE Core API',
            'version': '1.0.0',
            'system': 'FATE Core RPG'
        })
    
    @app.route('/fate_generated_images/<path:filename>')
    def serve_generated_image(filename):
        """Serve generated images"""
        try:

            

            # Get the absolute path to the images directory
            images_dir = os.path.abspath('fate_generated_images')
            
            # Security check - ensure the path is within the images directory
            requested_path = os.path.abspath(os.path.join(images_dir, filename))
            if not requested_path.startswith(images_dir):
                return jsonify({'error': 'Invalid path'}), 403
            
            # Check if file exists
            if not os.path.exists(requested_path):
                return jsonify({'error': 'Image not found'}), 404
            
            # Serve the file
            directory = os.path.dirname(requested_path)
            filename = os.path.basename(requested_path)
            return send_from_directory(directory, filename)
            
        except Exception as e:
            return jsonify({'error': f'Error serving image: {str(e)}'}), 500
    
    @app.route('/', methods=['GET'])
    def root():
        """Root endpoint with FATE API documentation"""
        return jsonify({
            'message': 'FATE Core API - AI Dungeon Master',
            'version': '1.0.0',
            'system': 'FATE Core RPG',
            'description': 'Conversational FATE gameplay with system buttons',
            'endpoints': {
                'POST /api/fate/start': 'Start new FATE game',
                'POST /api/fate/action': 'Process natural language action',
                'GET /api/fate/character': 'Check character sheet (Button 5)',
                'GET /api/fate/situation': 'Review situation (Button 6)',
                'GET /api/fate/aspect': 'Get available aspects (Button 7)',
                'POST /api/fate/aspect': 'Invoke aspect (Button 7)',
                'POST /api/fate/quit': 'Quit game (Button 0)',
                'GET /api/fate/status': 'Get game status',
                'POST /api/fate/image/character': 'Generate character portrait',
                'POST /api/fate/image/scene': 'Generate scene visualization',
                'POST /api/fate/image/aspect': 'Generate aspect visualization',
                'GET /api/fate/character/with-image': 'Button 5 + character image',
                'GET /api/fate/situation/with-image': 'Button 6 + situation image',
                'GET /health': 'Health check'
            },
            'system_buttons': [
                '5. Check character sheet',
                '6. Review situation',
                '7. Invoke an aspect',
                '0. Quit game'
            ],
            'features': [
                'Natural language processing',
                'FATE Core rules integration',
                'Character sheet management',
                'Aspect invocation system',
                'Fate points tracking',
                'Rich narrative responses',
                'AI image generation',
                'Character portraits',
                'Scene visualizations',
                'Aspect visualizations'
            ]
        })
    
    return app


def _get_or_create_manifest() -> str:
    """Get existing manifest or create a default one."""
    # Check for existing manifests
    manifest_paths = [
        "manifests/manifest_world.yaml",
        "manifests/manifest_seed.yaml"
    ]
    
    for path in manifest_paths:
        if os.path.exists(path):
            print(f"📄 Using existing manifest: {path}")
            return path
    
    # Create a default manifest
    default_manifest = """
world_id: "fate_default_world"
world_name: "The Crossroads"
language: "English"

high_level_inspiration:
  core_concept: "A world where ancient magic meets modern problems"

narrative_bible:
  synopsis: "The old ways are dying, but magic still flows through the world. Ancient powers stir as modern civilization encroaches on mystical places. Heroes must navigate between tradition and progress."
  
  main_characters:
    - name: "Elena Brightforge"
      aspect: "Last of the Old Smiths"
      role: "Keeper of ancient crafting secrets"
    
    - name: "Marcus Steele" 
      aspect: "Corporate Mage Hunter"
      role: "Represents the new order"
  
  key_locations:
    - name: "The Crossroads Tavern"
      description: "Where old and new worlds meet"
    
    - name: "The Forgotten Forge"
      description: "Ancient smithy with mystical properties"
  
  plot_hooks:
    - title: "The Last Enchantment"
      description: "Ancient magic items are losing their power"
      stakes: "Will magic disappear from the world forever?"
    
    - title: "The Corporate Incursion"
      description: "A corporation wants to buy sacred lands"
      stakes: "Can tradition survive modernization?"
"""
    
    # Save default manifest
    os.makedirs("fate_game/data", exist_ok=True)
    manifest_path = "fate_game/data/default_manifest.yaml"
    
    with open(manifest_path, 'w', encoding='utf-8') as f:
        f.write(default_manifest)
    
    print(f"📄 Created default manifest: {manifest_path}")
    return manifest_path


def run_fate_server(host='localhost', port=5001, debug=True):
    """Run the FATE Flask server"""
    if not FLASK_AVAILABLE:
        print("❌ Flask not available. Install with: pip install flask flask-cors")
        return
    
    app = create_fate_app()
    
    print(f"🎭 Starting FATE Core API server...")
    print(f"📍 Server running at: http://{host}:{port}")
    print(f"📖 API documentation: http://{host}:{port}/")
    print(f"🏥 Health check: http://{host}:{port}/health")
    print("=" * 60)
    print("🎮 FATE Core System Buttons:")
    print("  5. Check character sheet")
    print("  6. Review situation")
    print("  7. Invoke an aspect")
    print("  0. Quit game")
    print("=" * 60)
    print("💡 Frontend Integration:")
    print("  • Main input: Natural language text box")
    print("  • System buttons: Call respective endpoints")
    print("  • All responses: JSON with success/message/data")
    print("  • CORS enabled for web frontend")
    print("=" * 60)
    
    app.run(host=host, port=port, debug=debug)


if __name__ == "__main__":
    run_fate_server()