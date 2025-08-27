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


class FATEGame:
    """Main FATE game controller."""

    def __init__(self):
        self.presenter = FATEPresenter()
        self.ai_provider = None
        self.narrator = None
        self.engine = None
        self.game_state: Optional[FATEGameState] = None

    def initialize(self):
        """Initialize the game systems."""
        print("🎲 Initializing FATE Core AI Dungeon Master...")

        try:
            # Initialize AI provider
            self.ai_provider = get_ai_provider()
            print("✅ AI Provider initialized")

            # Initialize narrator
            self.narrator = FATENarrator(self.ai_provider)
            print("✅ FATE Narrator initialized")

            # Initialize engine
            self.engine = FATEEngine()
            print("✅ FATE Engine initialized")

            return True

        except Exception as e:
            print(f"❌ Initialization failed: {e}")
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

    def create_character(self) -> bool:
        """Create player character."""
        print("\n👤 CHARACTER CREATION")
        print("=" * 40)

        try:
            # Get character details
            name = self.presenter.get_player_input("Enter your character's name: ")
            if not name:
                return False

            print("\nIn FATE, your character is defined by aspects.")
            print("Aspects are short phrases that describe who you are.")

            concept = self.presenter.get_player_input("High Concept (who you are): ")
            if not concept:
                concept = "Brave Adventurer"

            trouble = self.presenter.get_player_input(
                "Trouble (what complicates your life): "
            )
            if not trouble:
                trouble = "Can't Resist a Challenge"

            print(f"\n✅ Character created: {name}")
            print(f"   High Concept: {concept}")
            print(f"   Trouble: {trouble}")

            # Create character in game state
            self.game_state.create_player_character(
                name=name,
                concept=concept,
                trouble=trouble,
                aspects=[
                    "Quick Thinking",
                    "Loyal Friend",
                ],  # Default additional aspects
                skills={
                    "Fight": 2,
                    "Notice": 3,
                    "Athletics": 2,
                    "Rapport": 1,
                    "Will": 2,
                    "Investigate": 2,
                },
            )

            return True

        except KeyboardInterrupt:
            return False

    def game_loop(self):
        """Main game loop."""
        print("\n🎭 Starting your FATE adventure...")

        while True:
            try:
                # Get current situation
                situation = self._get_current_situation()

                # Generate scene
                narration, options = self.narrator.narrate_scene(situation)

                # Present scene
                self.presenter.present_scene(narration, options, situation)

                # Get player choice
                choice = self.presenter.get_player_input("Your choice: ")

                if choice == "0":
                    break

                # Handle special commands
                if choice == str(len(options) + 1):
                    self._show_character_sheet()
                    continue
                elif choice == str(len(options) + 2):
                    self._show_situation_review(situation)
                    continue
                elif choice == str(len(options) + 3):
                    self._handle_aspect_invocation()
                    continue

                # Handle regular choices
                try:
                    choice_idx = int(choice) - 1
                    if 0 <= choice_idx < len(options):
                        selected_action = options[choice_idx]
                        self._resolve_action(selected_action, situation)
                    else:
                        print("Invalid choice. Please try again.")
                except ValueError:
                    # Treat as free-form action
                    self._resolve_action(choice, situation)

            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Game error: {e}")
                continue

        self.presenter.present_game_over("Thanks for playing FATE Core!")

    def _get_current_situation(self) -> Dict[str, Any]:
        """Get current game situation for the narrator."""
        if not self.game_state:
            return {}

        current_location = self.game_state.get_current_location()
        active_issues = self.game_state.get_active_issues()

        return {
            "current_place": {
                "name": current_location.name if current_location else "Unknown",
                "description": current_location.description if current_location else "",
                "aspects": current_location.aspects if current_location else [],
            },
            "active_issues": [
                {
                    "name": issue.name,
                    "description": issue.description,
                    "type": issue.issue_type,
                }
                for issue in active_issues
            ],
            "player_aspects": (
                [
                    self.game_state.player_character.concept,
                    self.game_state.player_character.trouble,
                ]
                + self.game_state.player_character.aspects
                if self.game_state.player_character
                else []
            ),
            "world_aspects": self.game_state.world_aspects,
            "scene_aspects": [],  # TODO: Implement scene aspects
            "fate_points": (
                self.game_state.player_character.fate_points
                if self.game_state.player_character
                else 3
            ),
            "session_log": self.game_state.session_log[-5:],  # Last 5 events
        }

    def _resolve_action(self, action: str, situation: Dict[str, Any]):
        """Resolve a player action."""
        try:
            # Use narrator to resolve action
            outcome, updates = self.narrator.resolve_action(action, situation)

            # Present result
            self.presenter.present_action_result(outcome, updates)

            # Apply updates to game state
            self._apply_updates(updates)

            # Log the action
            if self.game_state:
                self.game_state.log_event(f"Action: {action}")

        except Exception as e:
            print(f"❌ Action resolution failed: {e}")

    def _apply_updates(self, updates: Dict[str, Any]):
        """Apply game updates from action resolution."""
        if not self.game_state:
            return

        # Handle fate point changes
        if updates.get("fate_points_change"):
            change = updates["fate_points_change"]
            if self.game_state.player_character:
                self.game_state.player_character.fate_points += change
                self.game_state.player_character.fate_points = max(
                    0, self.game_state.player_character.fate_points
                )

        # Handle issue progress
        if updates.get("issue_progress"):
            self.game_state.add_major_event(updates["issue_progress"])

    def _show_character_sheet(self):
        """Show character sheet."""
        if self.game_state and self.game_state.player_character:
            char_data = {
                "nombre": self.game_state.player_character.name,
                "concepto_principal": self.game_state.player_character.concept,
                "problema": self.game_state.player_character.trouble,
                "aspectos_adicionales": self.game_state.player_character.aspects,
                "habilidades": self.game_state.player_character.skills,
                "puntos_destino": self.game_state.player_character.fate_points,
                "recarga": self.game_state.player_character.refresh,
                "estres_fisico": self.game_state.player_character.physical_stress,
                "estres_mental": self.game_state.player_character.mental_stress,
                "consecuencias": [],
            }
            self.presenter.present_character_sheet(char_data)
        else:
            print("❌ No character data available")

    def _show_situation_review(self, situation: Dict[str, Any]):
        """Show situation review."""
        self.presenter.present_situation_review(situation)

    def _handle_aspect_invocation(self):
        """Handle aspect invocation."""
        if not self.game_state or not self.game_state.player_character:
            print("❌ No character available")
            return

        aspects = [
            self.game_state.player_character.concept,
            self.game_state.player_character.trouble,
        ] + self.game_state.player_character.aspects

        print("\n🏷️  Your Aspects:")
        for i, aspect in enumerate(aspects, 1):
            print(f"  {i}. {aspect}")

        choice = self.presenter.get_player_input(
            "Which aspect to invoke (or 0 to cancel): "
        )

        try:
            choice_idx = int(choice) - 1
            if 0 <= choice_idx < len(aspects):
                selected_aspect = aspects[choice_idx]
                print(f"✅ You invoke '{selected_aspect}' for your next action!")
                print("This will give you +2 to your roll or let you reroll.")
            elif choice == "0":
                print("Cancelled aspect invocation.")
            else:
                print("Invalid choice.")
        except ValueError:
            print("Invalid choice.")

    def run(self):
        """Run the complete FATE game."""
        # Welcome
        self.presenter.present_welcome()

        # Initialize systems
        if not self.initialize():
            return

        # Create or load world
        print("\n🌍 World Setup")
        print("1. Create new world")
        print("2. Load existing world")

        choice = self.presenter.get_player_input("Choose option (1-2): ")

        if choice == "1":
            if not self.create_new_world():
                return
            if not self.load_world():
                return
        elif choice == "2":
            if not self.load_world():
                print("Failed to load world. Creating new one...")
                if not self.create_new_world():
                    return
                if not self.load_world():
                    return
        else:
            print("Invalid choice. Creating new world...")
            if not self.create_new_world():
                return
            if not self.load_world():
                return

        # Create character
        if not self.create_character():
            return

        # Start game loop
        self.game_loop()


def main():
    """Main entry point."""
    try:
        game = FATEGame()
        game.run()
    except KeyboardInterrupt:
        print("\n\nGame interrupted. Goodbye!")
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    main()
