#!/usr/bin/env python3
"""
FATE Core AI Dungeon Master - Main Entry Point

A complete FATE Core gaming experience powered by AI.
Features Issues, Faces, Places, and collaborative storytelling.
"""

import os
import sys
from typing import Any, Dict, Optional

# Add current directory to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from ai.ai_factory import get_ai_provider
from ai.fate_narrator import FATENarrator
from core.fate_engine import FATEEngine
from core.fate_state import FATEGameState
from ui.fate_presenter import FATEPresenter
from world_generation.fate_director import FATEDirector


from api.fate_api import FATEGameAPI

class FATEGame:
    """Main FATE game controller."""

    def __init__(self, language: str = 'es'):
        self.presenter = FATEPresenter()
        self.api = FATEGameAPI(language=language)
        self.narrator = self.api.narrator # Get narrator from the API
        self.game_state: Optional[FATEGameState] = None # Will be managed by API

    def initialize(self):
        """Initialize the game systems (now handled by FATEGameAPI)."""
        print("🎲 Initializing FATE Core AI Dungeon Master...")
        if self.api and self.narrator:
            print("✅ Game systems initialized via FATEGameAPI.")
            return True
        else:
            print("❌ Initialization failed: FATEGameAPI could not be initialized.")
            return False

    def create_new_world(self) -> bool:
        """Create a new FATE world using the director."""
        print("\n🌍 Creating new FATE world...")

        try:
            # Use default manifest or create a simple one
            manifest_path = self._get_or_create_manifest()

            # Create FATE director
            director = FATEDirector(self.ai_provider, manifest_path)

            # Generate world
            director.create_fate_world()

            # Save world data
            world_output_path = "data/current_world.json"
            director.assemble_fate_world(world_output_path)

            print("✅ FATE world created successfully")
            return True

        except Exception as e:
            print(f"❌ World creation failed: {e}")
            return False

    def _get_or_create_manifest(self) -> str:
        """Get existing manifest or create a default one."""
        # Check for existing manifests
        manifest_paths = [
            "manifests/manifest_world.yaml",
            "manifests/manifest_seed.yaml",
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
        os.makedirs("data", exist_ok=True)
        manifest_path = "data/default_manifest.yaml"

        with open(manifest_path, "w", encoding="utf-8") as f:
            f.write(default_manifest)

        print(f"📄 Created default manifest: {manifest_path}")
        return manifest_path

    def load_world(self, world_path: str = "data/current_world.json") -> bool:
        """Load a FATE world."""
        try:
            import json

            if not os.path.exists(world_path):
                print(f"❌ World file not found: {world_path}")
                return False

            with open(world_path, "r", encoding="utf-8") as f:
                world_data = json.load(f)

            # Initialize game state with world data
            self.game_state = FATEGameState(world_data)

            print(f"✅ World loaded: {self.game_state.world_name}")
            return True

        except Exception as e:
            print(f"❌ Failed to load world: {e}")
            return False

    def create_character_and_start_game(self):
        """Get character details from user and start the game via the API."""
        print("\n👤 CHARACTER CREATION")
        print("=" * 40)
        s = self.api.strings

        try:
            name = self.presenter.get_player_input(s.get('prompt_char_name', default="Enter your character's name: "))
            if not name:
                return False

            concept = self.presenter.get_player_input(s.get('prompt_high_concept', default="High Concept (who you are): "))
            if not concept:
                concept = "Brave Adventurer"

            response = self.api.start_new_game(
                character_name=name,
                character_concept=concept,
                language=self.api.language
            )

            if response.success:
                print(f"\n✅ {s.get('character_created_successfully', default='Character created')}: {name}")
                self.presenter.present_narrative(response.data.get('narrative', ''))
                self.game_state = self.api.current_game_state # Keep a reference
            else:
                print(f"❌ {s.get('error_starting_game', default='Error starting game')}: {response.message}")

        except KeyboardInterrupt:
            return False

    def game_loop(self):
        """Main game loop, now driven by the API."""
        print("\n🎭 Starting your FATE adventure...")
        s = self.api.strings

        while self.api.game_active:
            try:
                # The API will now manage the situation, narration, and options
                # For a console app, we can simplify and just process free-form input

                user_input = self.presenter.get_player_input(s.get('prompt_your_action', default="\nWhat do you do? "))

                if user_input.lower() in ['quit', 'exit', 'salir']:
                    response = self.api.quit_game()
                    self.presenter.present_narrative(response.data.get('farewell', ''))
                    break

                # System buttons can be handled with special commands
                if user_input.lower() == 'sheet':
                    response = self.api.check_character_sheet()
                    self.presenter.present_narrative(response.data.get('character_sheet', ''))
                    continue
                if user_input.lower() == 'situation':
                    response = self.api.review_situation()
                    self.presenter.present_narrative(response.data.get('situation_review', ''))
                    continue
                if user_input.lower() == 'invoke':
                    response = self.api.invoke_aspect() # Get available aspects
                    self.presenter.present_narrative(response.data.get('available_aspects', ''))
                    aspect_to_invoke = self.presenter.get_player_input(s.get('prompt_invoke_aspect', default="Which aspect to invoke? "))
                    if aspect_to_invoke:
                        response = self.api.invoke_aspect(aspect_name=aspect_to_invoke)
                        self.presenter.present_narrative(response.data.get('invocation_result', ''))
                    continue

                # Process natural language action
                response = self.api.process_natural_language_action(user_input)
                if response.success:
                    self.presenter.present_narrative(response.data.get('narrative', ''))
                else:
                    print(f"❌ {s.get('error_processing_action', default='Error')}: {response.message}")

            except KeyboardInterrupt:
                response = self.api.quit_game()
                self.presenter.present_narrative(response.data.get('farewell', ''))
                break
            except Exception as e:
                print(f"❌ {s.get('error_game_loop', default='Game loop error')}: {e}")
                continue

    def run(self):
        """Run the complete FATE game."""
        self.presenter.present_welcome()
        if not self.initialize():
            return

        # World setup logic remains complex, will refactor later if needed.
        # For now, let's assume a world exists.
        load_result = self.api.load_current_world()
        if not load_result.success:
            print(f"❌ Could not load world: {load_result.message}")
            # Potentially call a world creation routine here
            return

        # Create character and start game via API
        self.create_character_and_start_game()

        # The game loop will now be simpler, mostly interacting with the API
        self.game_loop()


def main():
    """Main entry point."""
    try:
        # Ask for language
        print("Please select a language:")
        print("1. English")
        print("2. Español")
        lang_choice = input("Choose (1-2): ")
        language = 'es' if lang_choice == '2' else 'en'

        game = FATEGame(language=language)
        game.run()
    except KeyboardInterrupt:
        print("\n\nGame interrupted. Goodbye!")
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    main()
