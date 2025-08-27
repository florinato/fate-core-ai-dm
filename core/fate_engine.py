#!/usr/bin/env python3
"""
FATE Engine - Core game engine specifically designed for FATE Core system.

Handles FATE-specific mechanics:
- Issues and their progression
- Faces and their relationships
- Places and their aspects
- Scenarios and scene management
- Aspect invocation and compulsion
"""

import json
import random
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from core.fate_models import (FATEAction, MotorFATE, PersonajeFATE,
                              ResultadoFATE)
from core.fate_state import FATEGameState, FATEScene


@dataclass
class FATEIssue:
    """Represents a FATE issue (current or impending)."""

    name: str
    description: str
    type: str  # "current" or "impending"
    status: str = "active"  # "active", "resolved", "escalated"
    related_faces: List[str] = None
    related_places: List[str] = None
    story_hooks: List[str] = None

    def __post_init__(self):
        if self.related_faces is None:
            self.related_faces = []
        if self.related_places is None:
            self.related_places = []
        if self.story_hooks is None:
            self.story_hooks = []


@dataclass
class FATEFace:
    """Represents a FATE face (important NPC)."""

    id: str
    name: str
    description: str
    motivation: str
    aspects: List[str]
    related_issue: str
    status: str = "neutral"  # "ally", "enemy", "neutral", "complicated"
    dialogue_style: str = ""
    last_interaction: str = ""


@dataclass
class FATEPlace:
    """Represents a FATE place (significant location)."""

    id: str
    name: str
    description: str
    aspects: List[str]
    connections: List[str] = None  # Connected places
    story_potential: str = ""
    visited: bool = False
    current_scene_aspects: List[str] = None

    def __post_init__(self):
        if self.connections is None:
            self.connections = []
        if self.current_scene_aspects is None:
            self.current_scene_aspects = []


class FATEEngine:
    """Main FATE game engine."""

    def __init__(self):
        self.motor_fate = MotorFATE()
        self.game_state: Optional[FATEGameState] = None
        self.ai_provider = None
        self._initialize_ai_provider()

    def _initialize_ai_provider(self):
        """Initialize AI provider for the engine."""
        try:
            from ai.gemini_provider import GeminiProvider

            self.ai_provider = GeminiProvider()
            print("✅ AI Provider initialized successfully.")
        except Exception as e:
            print(f"⚠️ Failed to initialize AI provider: {e}")
            self.ai_provider = None

    def initialize_game(
        self, world_data: Dict[str, Any], player_name: str
    ) -> FATEGameState:
        """Initialize a new FATE game from world data."""
        print("🎲 Initializing FATE game...")

        # Extract world elements
        world_info = world_data.get("world", {})
        fate_elements = world_data.get("fate_elements", {})

        # Create issues
        issues = []
        for issue_data in fate_elements.get("issues", []):
            issue = FATEIssue(
                name=issue_data.get("name", "Unknown Issue"),
                description=issue_data.get("description", ""),
                type=issue_data.get("type", "current"),
                related_faces=issue_data.get("related_faces", []),
                related_places=issue_data.get("related_places", []),
                story_hooks=issue_data.get("story_hooks", []),
            )
            issues.append(issue)

        # Create faces
        faces = {}
        for face_data in fate_elements.get("faces", []):
            face = FATEFace(
                id=face_data.get("id", "unknown_face"),
                name=face_data.get("name", "Unknown"),
                description=face_data.get("description", ""),
                motivation=face_data.get("motivation", ""),
                aspects=face_data.get("aspects", []),
                related_issue=face_data.get("related_issue", ""),
                dialogue_style=face_data.get("dialogue_style", ""),
            )
            faces[face.id] = face

        # Create places
        places = {}
        for place_data in fate_elements.get("places", []):
            place = FATEPlace(
                id=place_data.get("id", "unknown_place"),
                name=place_data.get("name", "Unknown Place"),
                description=place_data.get("description", ""),
                aspects=place_data.get("aspects", []),
                connections=place_data.get("connections", []),
                story_potential=place_data.get("story_potential", ""),
            )
            places[place.id] = place

        # Initialize game state
        self.game_state = FATEGameState(world_data)

        # Create player character using the correct interface
        self.game_state.create_player_character(
            name=player_name,
            concept=f"{player_name}, Adventurer",
            trouble="Gets into trouble easily",
            aspects=["Quick Thinking", "Loyal Friend"],
            skills={
                "Fight": 2,
                "Notice": 3,
                "Athletics": 2,
                "Rapport": 1,
                "Will": 2,
                "Investigate": 2,
            },
        )

        print(f"✅ FATE game initialized for {player_name}")
        return self.game_state

    def get_current_situation(self) -> Dict[str, Any]:
        """Get current game situation for AI narrator."""
        if not self.game_state or not self.game_state.player_character:
            return {}

        current_place = self.game_state.get_current_location()
        active_issues = self.game_state.get_active_issues()

        return {
            "current_place": {
                "name": current_place.name if current_place else "Unknown",
                "description": current_place.description if current_place else "",
                "aspects": current_place.aspects if current_place else [],
            },
            "active_issues": [
                {
                    "name": issue.name,
                    "description": issue.description,
                    "type": issue.issue_type,
                }
                for issue in active_issues
            ],
            "player_aspects": [
                self.game_state.player_character.concept,
                self.game_state.player_character.trouble,
            ]
            + self.game_state.player_character.aspects,
            "world_aspects": self.game_state.world_aspects,
            "scene_aspects": [],  # Scene aspects would be managed differently
            "fate_points": self.game_state.player_character.fate_points,
            "session_log": self.game_state.session_log[-5:],  # Last 5 events
        }

    def resolve_fate_action(
        self,
        action_description: str,
        difficulty: int = 0,
        aspects_invoked: List[str] = None,
    ) -> Dict[str, Any]:
        """Resolve a FATE action using the core mechanics."""
        if not self.game_state or not self.game_state.player_character:
            raise ValueError("Game not initialized")

        # For now, return a simple resolution
        # This would need to be integrated with the actual FATE mechanics

        # Update fate points if aspects were invoked
        if aspects_invoked:
            self.game_state.player_character.fate_points -= len(aspects_invoked)
            self.game_state.player_character.fate_points = max(
                0, self.game_state.player_character.fate_points
            )

        # Log the action
        self.game_state.log_event(f"Action: {action_description}")

        return {
            "success": True,
            "description": f"You attempt to {action_description}",
            "fate_points_remaining": self.game_state.player_character.fate_points,
        }

    def _determine_skill_for_action(self, action: str) -> str:
        """Determine which skill to use for an action."""
        action_lower = action.lower()

        skill_mapping = {
            "fight": ["attack", "combat", "fight", "battle"],
            "athletics": ["run", "jump", "climb", "dodge", "move"],
            "notice": ["look", "search", "observe", "spot", "notice"],
            "investigate": ["examine", "research", "analyze", "study"],
            "rapport": ["talk", "convince", "charm", "persuade", "social"],
            "will": ["resist", "endure", "concentrate", "focus"],
        }

        for skill, keywords in skill_mapping.items():
            if any(keyword in action_lower for keyword in keywords):
                return skill

        return "notice"  # Default skill

    def _determine_fate_action(self, action: str) -> FATEAction:
        """Determine which FATE action this represents."""
        action_lower = action.lower()

        if any(word in action_lower for word in ["attack", "fight", "strike"]):
            return FATEAction.ATACAR
        elif any(word in action_lower for word in ["defend", "block", "protect"]):
            return FATEAction.DEFENDER
        elif any(word in action_lower for word in ["advantage", "create", "setup"]):
            return FATEAction.CREAR_VENTAJA
        else:
            return FATEAction.SUPERAR

    def move_to_place(self, place_id: str) -> bool:
        """Move player to a different place."""
        if not self.game_state or place_id not in self.game_state.places:
            return False

        old_location = self.game_state.get_current_location()
        self.game_state.current_location_id = place_id
        new_location = self.game_state.get_current_location()

        # Log the movement
        self.game_state.log_event(
            f"Moved from {old_location.name if old_location else 'unknown'} to {new_location.name if new_location else 'unknown'}"
        )

        return True

    def add_scene_aspect(self, aspect: str) -> None:
        """Add a temporary scene aspect."""
        if self.game_state and self.game_state.current_scene:
            self.game_state.current_scene.add_aspect(aspect)

    def remove_scene_aspect(self, aspect: str) -> None:
        """Remove a scene aspect."""
        if self.game_state and self.game_state.current_scene:
            self.game_state.current_scene.remove_aspect(aspect)

    def get_available_places(self) -> List[Dict[str, Any]]:
        """Get places the player can visit."""
        if not self.game_state:
            return []

        # In FATE, movement is more narrative - return all significant places
        return [
            {
                "id": place.id,
                "name": place.name,
                "description": place.description,
                "aspects": place.aspects,
            }
            for place in self.game_state.places.values()
            if place.id != self.game_state.current_location_id
        ]

    def get_relevant_faces(self) -> List[Dict[str, Any]]:
        """Get faces relevant to current situation."""
        if not self.game_state:
            return []

        active_issues = [issue.name for issue in self.game_state.get_active_issues()]

        relevant_faces = []
        for npc in self.game_state.npcs.values():
            # NPC is relevant if connected to active issues
            if any(issue in active_issues for issue in npc.related_issues):
                relevant_faces.append(
                    {
                        "id": npc.id,
                        "name": npc.name,
                        "description": npc.description,
                        "motivation": npc.motivation,
                        "aspects": npc.aspects,
                    }
                )

        return relevant_faces

    def save_game_state(self, filepath: str) -> None:
        """Save current game state to file."""
        if not self.game_state:
            return

        # Use the game state's built-in save method if available
        try:
            self.game_state.save_to_file(filepath)
        except AttributeError:
            # Fallback to basic save
            save_data = {
                "session_id": self.game_state.session_id,
                "world_name": self.game_state.world_name,
                "world_aspects": self.game_state.world_aspects,
                "current_location_id": self.game_state.current_location_id,
                "session_log": self.game_state.session_log,
            }
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(save_data, f, indent=2, ensure_ascii=False)

    def load_game_state(self, filepath: str) -> bool:
        """Load game state from file."""
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                save_data = json.load(f)

            # Reconstruct game state
            # This would need proper deserialization logic
            # For now, return success
            return True

        except Exception as e:
            print(f"Error loading game state: {e}")
            return False
