#!/usr/bin/env python3
"""
Simple web server for FATE Game API
Handles the 4 system buttons and natural language input
"""

from typing import Any, Dict

from .fate_api import APIResponse, FATEGameAPI


class FATEWebServer:
    """Simple web server wrapper for FATE Game API"""
    
    def __init__(self):
        self.fate_api = FATEGameAPI()
    
    def handle_request(self, endpoint: str, method: str = "GET", data: Dict[str, Any] = None) -> Dict[str, Any]:
        """Handle web requests and route to appropriate FATE API methods"""
        
        try:
            if endpoint == "/api/fate/start" and method == "POST":
                character_name = data.get('character_name', 'Héroe') if data else 'Héroe'
                character_concept = data.get('character_concept') if data else None
                response = self.fate_api.start_new_game(character_name, character_concept)
                
            elif endpoint == "/api/fate/action" and method == "POST":
                if not data or 'input' not in data:
                    response = APIResponse(False, "Missing 'input' in request data")
                else:
                    response = self.fate_api.process_natural_language_action(data['input'])
                    
            elif endpoint == "/api/fate/character" and method == "GET":
                # Button 5: Check character sheet
                response = self.fate_api.check_character_sheet()
                
            elif endpoint == "/api/fate/situation" and method == "GET":
                # Button 6: Review situation
                response = self.fate_api.review_situation()
                
            elif endpoint == "/api/fate/aspect" and method == "POST":
                # Button 7: Invoke aspect
                aspect_name = data.get('aspect_name') if data else None
                response = self.fate_api.invoke_aspect(aspect_name)
                
            elif endpoint == "/api/fate/aspect" and method == "GET":
                # Button 7: Get available aspects
                response = self.fate_api.invoke_aspect()
                
            elif endpoint == "/api/fate/quit" and method == "POST":
                # Button 0: Quit game
                response = self.fate_api.quit_game()
                
            elif endpoint == "/api/fate/status" and method == "GET":
                response = self.fate_api.get_game_status()
            
            # Image generation endpoints
            elif endpoint == "/api/fate/image/character" and method == "POST":
                response = self.fate_api.generate_character_portrait()
                
            elif endpoint == "/api/fate/image/scene" and method == "POST":
                response = self.fate_api.generate_scene_visualization()
                
            elif endpoint == "/api/fate/image/aspect" and method == "POST":
                aspect_name = data.get('aspect_name') if data else None
                context = data.get('context', '') if data else ''
                if not aspect_name:
                    response = APIResponse(False, "Missing 'aspect_name' in request data")
                else:
                    response = self.fate_api.generate_aspect_visualization(aspect_name, context)
            
            # Enhanced buttons with image generation
            elif endpoint == "/api/fate/character/with-image" and method == "GET":
                response = self.fate_api.check_character_sheet(generate_image=True)
                
            elif endpoint == "/api/fate/situation/with-image" and method == "GET":
                response = self.fate_api.review_situation(generate_image=True)
                
            else:
                response = APIResponse(False, f"Unknown endpoint: {endpoint}")
                
            return response.to_dict()
            
        except Exception as e:
            error_response = APIResponse(False, f"Server error: {str(e)}")
            return error_response.to_dict()


def test_fate_api():
    """Test the FATE API functionality"""
    server = FATEWebServer()
    
    print("🎭 Testing FATE Core API")
    print("=" * 60)
    
    # Test 1: Start FATE game
    print("1. Starting new FATE game...")
    result = server.handle_request("/api/fate/start", "POST", {
        "character_name": "Kael el Guerrero",
        "character_concept": "Espadachín Honorable en Busca de Venganza"
    })
    print(f"   ✅ Success: {result['success']}")
    print(f"   📝 Message: {result['message']}")
    if result['data'] and 'narrative' in result['data']:
        print(f"   🎭 Narrative: {result['data']['narrative'][:100]}...")
    print()
    
    # Test 2: Natural language actions
    print("2. Testing natural language actions...")
    test_actions = [
        "Miro alrededor de la taberna buscando aventureros interesantes",
        "Me acerco a Marta la tabernera para preguntarle sobre los rumores",
        "Quiero hablar con Gareth el veterano sobre la torre abandonada"
    ]
    
    for i, action in enumerate(test_actions, 1):
        print(f"   Action {i}: '{action[:50]}...'")
        result = server.handle_request("/api/fate/action", "POST", {"input": action})
        print(f"   ✅ Success: {result['success']}")
        if result['data'] and 'narrative' in result['data']:
            print(f"   🎭 Response: {result['data']['narrative'][:80]}...")
        print()
    
    # Test 3: Button 5 - Check character sheet
    print("3. Button 5 - Check character sheet...")
    result = server.handle_request("/api/fate/character", "GET")
    print(f"   ✅ Success: {result['success']}")
    if result['data'] and 'character_sheet' in result['data']:
        sheet_lines = result['data']['character_sheet'].split('\n')[:5]
        print(f"   📋 Sheet preview: {sheet_lines[0]}")
        print(f"                     {sheet_lines[2] if len(sheet_lines) > 2 else ''}")
    print()
    
    # Test 4: Button 6 - Review situation
    print("4. Button 6 - Review situation...")
    result = server.handle_request("/api/fate/situation", "GET")
    print(f"   ✅ Success: {result['success']}")
    if result['data'] and 'situation_review' in result['data']:
        situation_lines = result['data']['situation_review'].split('\n')[:3]
        print(f"   🎬 Situation: {situation_lines[0] if situation_lines else 'N/A'}")
    print()
    
    # Test 5: Button 7 - Get available aspects
    print("5. Button 7 - Get available aspects...")
    result = server.handle_request("/api/fate/aspect", "GET")
    print(f"   ✅ Success: {result['success']}")
    if result['data'] and 'character_aspects' in result['data']:
        aspects = result['data']['character_aspects'][:3]
        print(f"   🎭 Aspects: {', '.join(aspects)}")
    print()
    
    # Test 6: Button 7 - Invoke specific aspect
    print("6. Button 7 - Invoke aspect...")
    result = server.handle_request("/api/fate/aspect", "POST", {
        "aspect_name": "Espadachín Honorable en Busca de Venganza"
    })
    print(f"   ✅ Success: {result['success']}")
    print(f"   📝 Message: {result['message']}")
    if result['data'] and 'fate_points_remaining' in result['data']:
        print(f"   💫 Fate Points: {result['data']['fate_points_remaining']}")
    print()
    
    # Test 7: Game status
    print("7. Game status check...")
    result = server.handle_request("/api/fate/status", "GET")
    print(f"   ✅ Success: {result['success']}")
    if result['data']:
        status = result['data']
        print(f"   🎮 Active: {status.get('active', False)}")
        print(f"   👤 Character: {status.get('character_name', 'Unknown')}")
        print(f"   💫 Fate Points: {status.get('fate_points', 'N/A')}")
    print()
    
    # Test 8: Button 0 - Quit game
    print("8. Button 0 - Quit game...")
    result = server.handle_request("/api/fate/quit", "POST")
    print(f"   ✅ Success: {result['success']}")
    print(f"   📝 Message: {result['message']}")
    print()
    
    print("🎉 All FATE API tests completed!")
    print("=" * 60)
    
    # API Summary
    # Test image generation
    print("9. Testing image generation...")
    
    # Test character portrait
    print("   9a. Generating character portrait...")
    result = server.handle_request("/api/fate/image/character", "POST")
    print(f"   ✅ Success: {result['success']}")
    if result['success'] and result['data']:
        print(f"   🖼️  Image: {result['data'].get('image_path', 'N/A')}")
    print()
    
    # Test scene visualization
    print("   9b. Generating scene visualization...")
    result = server.handle_request("/api/fate/image/scene", "POST")
    print(f"   ✅ Success: {result['success']}")
    if result['success'] and result['data']:
        print(f"   🖼️  Image: {result['data'].get('image_path', 'N/A')}")
    print()
    
    # Test aspect visualization
    print("   9c. Generating aspect visualization...")
    result = server.handle_request("/api/fate/image/aspect", "POST", {
        "aspect_name": "Espadachín Honorable en Busca de Venganza",
        "context": "Un héroe determinado en su búsqueda"
    })
    print(f"   ✅ Success: {result['success']}")
    if result['success'] and result['data']:
        print(f"   🖼️  Image: {result['data'].get('image_path', 'N/A')}")
    print()
    
    print("🎉 All FATE API tests completed!")
    print("=" * 60)
    
    print("\n📋 FATE API ENDPOINTS SUMMARY:")
    print("Available for frontend integration:")
    print("  POST /api/fate/start                - Start new FATE game")
    print("  POST /api/fate/action               - Process natural language")
    print("  GET  /api/fate/character            - Button 5: Character sheet")
    print("  GET  /api/fate/situation            - Button 6: Review situation")
    print("  GET  /api/fate/aspect               - Button 7: Available aspects")
    print("  POST /api/fate/aspect               - Button 7: Invoke aspect")
    print("  POST /api/fate/quit                 - Button 0: Quit game")
    print("  GET  /api/fate/status               - Get current status")
    print("\n🎨 IMAGE GENERATION ENDPOINTS:")
    print("  POST /api/fate/image/character      - Generate character portrait")
    print("  POST /api/fate/image/scene          - Generate scene visualization")
    print("  POST /api/fate/image/aspect         - Generate aspect visualization")
    print("  GET  /api/fate/character/with-image - Button 5 + character image")
    print("  GET  /api/fate/situation/with-image - Button 6 + situation image")
    
    print("\n💡 Frontend Integration Notes:")
    print("  • Main input: Text box for natural language actions")
    print("  • System buttons: 5, 6, 7, 0 as specified")
    print("  • All responses use success/message/data structure")
    print("  • Rich narrative responses with FATE Core context")
    print("  • Character sheet, situation, and aspect management")
    print("  • Fate points tracking and aspect invocation")


if __name__ == "__main__":
    test_fate_api()