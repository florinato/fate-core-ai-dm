"""
FATE Game API - Complete and functional implementation
Provides endpoints for conversational FATE gameplay with system buttons
"""

# Standard library imports
import glob
import json
import os
import random
import re
import sys
import tempfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

# Local imports
from utils.strings import StringManager

try:
    from ai.fate_narrator import FATENarrator
    from core.fate_engine import FATEEngine
    from core.fate_state import FATECharacter, FATEGameState
    from core.rag_manager import query_fate_rules
    from utils.fate_image_generator import (generate_aspect_image,
                                            generate_character_image,
                                            generate_scene_image,
                                            generate_situation_image)
    from world_generation.fate_director import FATEDirector

    FATE_IMPORTS_OK = True
except ImportError as e:
    print(f"Warning: FATE imports failed: {e}")
    FATE_IMPORTS_OK = False


@dataclass
class APIResponse:
    """Standard API response format"""

    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
    timestamp: str = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "message": self.message,
            "data": self.data,
            "timestamp": self.timestamp,
        }


class APIErrorHandler:
    """Centralized error handling for FATE API with unified methods."""

    @staticmethod
    def handle_error(error_type: str, reason: Optional[str] = None) -> APIResponse:
        messages = {
            "no_world": "No world loaded. Please load a world first.",
            "no_game": "No active game session. Please start a new game first.",
            "no_character": "No character data available. Please ensure a game is active and character is created.",
            "char_gen_failed": f"Failed to generate character: {reason}",
            "world_load_failed": f"Failed to load world: {reason}",
            "director_unavailable": "Director system not available. Please ensure AI provider is initialized.",
            "rag_unavailable": "RAG system not available. FATE rules consultation unavailable.",
        }
        message = messages.get(error_type, f"An unexpected error occurred: {reason}")
        return APIResponse(success=False, message=message)


class FATERulesConsultant:
    """RAG integration for FATE Core rules consultation."""

    def __init__(self):
        self.rag_available = FATE_IMPORTS_OK

    def _query_rag(self, query: str, n_results: int) -> List[Dict[str, Any]]:
        if not self.rag_available:
            return []
        try:
            return query_fate_rules(query, n_results=n_results)
        except Exception as e:
            print(f"RAG query failed: {e}")
            return []

    def get_character_creation_rules(self) -> Dict[str, Any]:
        results = self._query_rag(
            "character creation rules aspects skills stunts", n_results=3
        )
        return {
            "rules": [r.get("content", "") for r in results],
            "guidelines": "Use FATE Core character creation guidelines",
            "refresh": 3,
            "starting_points": 3,
        }

    def get_skill_guidelines(self) -> Dict[str, Any]:
        results = self._query_rag(
            "skill pyramid skill points skill ratings", n_results=2
        )
        default_skills = [
            "Fight",
            "Notice",
            "Athletics",
            "Rapport",
            "Will",
            "Investigate",
        ]
        return {
            "rules": [r.get("content", "") for r in results],
            "default_skills": default_skills,
        }

    def get_aspect_examples(self, theme: str) -> List[str]:
        query = f"aspect examples {theme} high concept trouble"
        results = self._query_rag(query, n_results=2)
        aspects = []
        for result in results:
            content = result.get("content", "")
            quoted_aspects = re.findall(r'"([^"]*)"', content)
            aspects.extend(quoted_aspects[:3])
        return aspects[:5]

    def get_fate_point_rules(self) -> Dict[str, Any]:
        results = self._query_rag("fate points refresh invoke compel", n_results=2)
        return {
            "rules": [r.get("content", "") for r in results],
            "refresh": 3,
            "starting_points": 3,
        }


class FATEGameAPI:
    """FATE Game API - Complete implementation"""

    def __init__(self, language: str = 'es'):
        self.current_session: Optional[str] = None
        self.game_active = False
        self.ai_provider = None
        self.narrator = None
        self.engine = None
        self.world_data = None
        self.current_game_state: Optional[FATEGameState] = None
        self.rag_consultant = FATERulesConsultant()
        self.conversation_logger = None
        self.language = language
        self.strings = StringManager(language)
        self._auto_load_world()
        self._initialize_systems()

    def _initialize_systems(self):
        """Initializes game systems if imports are successful."""
        if FATE_IMPORTS_OK:
            self.engine = FATEEngine()
            self.narrator = FATENarrator(self.engine)
            print("✅ Game systems (Engine, Narrator) initialized successfully.")
        else:
            print("⚠️ Game systems not initialized due to failed imports.")

    # Public API Endpoints
    def load_current_world(self) -> APIResponse:
        """Loads the current world (current_world.json)"""
        self.world_data = self._load_world_data()
        if not self.world_data:
            return APIErrorHandler.handle_error("no_world")
        world_name = self.world_data.get("world", {}).get("name", "Unknown World")
        return APIResponse(
            success=True,
            message=f"World '{world_name}' loaded successfully",
            data={"world_name": world_name},
        )

    def start_new_game(
        self, character_name: str = "Héroe", character_concept: str = None, language: str = 'es'
    ) -> APIResponse:
        """Starts a new FATE game session."""
        if not self.world_data:
            load_result = self.load_current_world()
            if not load_result.success:
                return load_result

        # Set language for the session
        self.language = language
        self.strings = StringManager(language)

        self.current_session = f"fate_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.game_active = True
        self.current_game_state = FATEGameState(self.world_data)
        self.current_game_state.language = language
        
        # Initialize conversation logger
        try:
            from utils.conversation_logger import ConversationLogger
            self.conversation_logger = ConversationLogger(self.current_session)
            self.conversation_logger.log_game_event("Game Started", {
                "character_name": character_name,
                "character_concept": character_concept,
                "world_name": self.world_data.get("world", {}).get("name", "Unknown World"),
                "language": language
            })
        except ImportError:
            print("⚠️ Conversation logger not available")

        character_concept = character_concept or "Aventurero Valiente"
        world_context = {
            "style": self.world_data.get("world", {}).get("style", ""),
            "world_aspects": self.world_data.get("world", {}).get("world_aspects", []),
        }

        try:
            char_data = self._generate_character_data(
                character_name, character_concept, world_context
            )
            self.current_game_state.create_player_character(
                name=char_data["name"],
                concept=char_data["high_concept"],
                trouble=char_data["trouble"],
                aspects=char_data["aspects"],
                skills=char_data["skills"],
            )
        except ValueError as e:
            return APIErrorHandler.handle_error("char_gen_failed", str(e))

        current_location = self.current_game_state.get_current_location()
        location_name = current_location.name if current_location else "Unknown Place"

        initial_story = self.strings.get('welcome_narrative',
                                         character_name=character_name,
                                         location_name=location_name,
                                         location_description=current_location.description)

        return APIResponse(
            success=True,
            message=self.strings.get('game_started_successfully'),
            data={
                "session_id": self.current_session,
                "narrative": initial_story,
                "character": self._build_character_data(),
                "available_actions": self._get_system_buttons(),
                "fate_points": self.current_game_state.player_character.fate_points,
                "world_loaded": True,
                "world_name": self.current_game_state.world_name,
                "current_location": location_name,
            },
        )

    def process_natural_language_action(self, user_input: str) -> APIResponse:
        """Processes player's natural language input."""
        if not self.game_active or not self.current_game_state:
            return APIErrorHandler.handle_error("no_game")

        try:
            if self.narrator and hasattr(self.narrator, 'logger'):
                self.narrator.logger.log_player_input(user_input, {"context": "natural_language_action"})
            
            fate_context = self._get_fate_context(user_input)
            narrative_response = self._generate_narrative_response(
                user_input, fate_context
            )
            character_data = self._build_character_data()

            return APIResponse(
                success=True,
                message=self.strings.get('action_processed'), # Assuming 'action_processed' key exists
                data={
                    "narrative": narrative_response,
                    "character": character_data,
                    "available_actions": self._get_system_buttons(),
                    "fate_points": self.current_game_state.player_character.fate_points,
                    "scene": self.current_game_state.get_current_location().name,
                },
            )
        except Exception as e:
            return APIResponse(
                success=False, message=f"Error processing action: {str(e)}"
            )

    def check_character_sheet(self, generate_image: bool = False) -> APIResponse:
        """Checks and displays the character sheet."""
        if not self.game_active or not self.current_game_state or not self.current_game_state.player_character:
            return APIErrorHandler.handle_error("no_game")

        char = self.current_game_state.player_character
        s = self.strings
        sheet_display = f"""{s.get('character_sheet_title')}

**{s.get('character_sheet_name')}:** {char.name}
**{s.get('character_sheet_concept')}:** {char.concept}
**{s.get('character_sheet_trouble')}:** {char.trouble}

**{s.get('character_sheet_aspects')}:**
• {char.concept} ({s.get('character_sheet_concept')})
• {char.trouble} ({s.get('character_sheet_trouble')})
{chr(10).join([f"• {aspect}" for aspect in char.aspects])}

**{s.get('character_sheet_skills')}:**
{chr(10).join([f"• {skill}: +{rating}" for skill, rating in char.skills.items()])}

**{s.get('character_sheet_fate_points')}:** {char.fate_points}/{char.refresh}

**{s.get('character_sheet_stress')}:**
• {s.get('character_sheet_physical')}: {self._format_stress_track(char.physical_stress)}
• {s.get('character_sheet_mental')}: {self._format_stress_track(char.mental_stress)}

**{s.get('character_sheet_consequences')}:**
{chr(10).join([f"• {severity}: {aspect}" for severity, aspect in char.consequences.items() if aspect]) or f"• {s.get('character_sheet_no_consequences')}"}"""

        response_data = {
            "character_sheet": sheet_display.strip(),
            "character": self._build_character_data(),
        }

        if generate_image:
            try:
                image_path = generate_character_image(response_data["character"], self.current_session)
                if image_path:
                    response_data["character_image"] = image_path
                    response_data["image_generated"] = True
            except Exception as e:
                print(f"Error generating character image: {e}")

        return APIResponse(success=True, message=self.strings.get('character_sheet_message'), data=response_data)

    def review_situation(self, generate_image: bool = False) -> APIResponse:
        """Reviews the current game situation."""
        if not self.game_active or not self.current_game_state:
            return APIErrorHandler.handle_error("no_game")

        current_location = self.current_game_state.get_current_location()
        situation_parts = self._get_situation_parts(current_location)
        situation_review = "\n".join(situation_parts)
        response_data = self._build_situation_data(current_location)
        response_data["situation_review"] = situation_review.strip()

        if generate_image:
            try:
                image_path = generate_situation_image(response_data, self.current_session)
                if image_path:
                    response_data["situation_image"] = image_path
                    response_data["image_generated"] = True
            except Exception as e:
                print(f"Error generating situation image: {e}")

        return APIResponse(success=True, message=self.strings.get('situation_review_message'), data=response_data)

    def invoke_aspect(self, aspect_name: str = None) -> APIResponse:
        """Invokes an aspect to gain a bonus."""
        if not self.game_active or not self.current_game_state:
            return APIErrorHandler.handle_error("no_game")

        char = self.current_game_state.player_character
        current_location = self.current_game_state.get_current_location()
        all_aspects = self._get_available_aspects(char, current_location)
        s = self.strings

        if aspect_name:
            if char.fate_points <= 0:
                return APIResponse(success=False, message=s.get('no_fate_points'))
            if aspect_name not in all_aspects:
                return APIResponse(success=False, message=s.get('aspect_not_available', aspect_name=aspect_name))

            char.fate_points -= 1
            invocation_result = f"{s.get('aspect_invocation_result_title')}\n\n{s.get('aspect_invocation_result_effect', aspect_name=aspect_name)}\n\n**{s.get('aspect_invocation_result_remaining')}:** {char.fate_points}"
            return APIResponse(
                success=True,
                message=s.get('aspect_invoked_successfully', aspect_name=aspect_name),
                data={
                    "invocation_result": invocation_result.strip(),
                    "fate_points_remaining": char.fate_points,
                    "aspect_invoked": aspect_name,
                },
            )
        else:
            aspects_display = self._get_aspects_display(char, current_location)
            return APIResponse(
                success=True,
                message=s.get('aspects_available_message'),
                data={
                    "available_aspects": aspects_display.strip(),
                    "fate_points": char.fate_points,
                },
            )

    def quit_game(self) -> APIResponse:
        """Ends the current game session."""
        s = self.strings
        session_id = self.current_session
        char = self.current_game_state.player_character if self.current_game_state else None
        char_name = char.name if char else 'Adventurer'
        final_fp = char.fate_points if char else 3

        if self.conversation_logger:
            self.conversation_logger.log_game_event("Game Ended", {
                "character_name": char_name,
                "final_fate_points": final_fp,
                "session_duration": self.conversation_logger._calculate_duration()
            })
            try:
                readable_file = self.conversation_logger.save_readable_log()
                print(f"📝 Conversation log saved: {readable_file}")
            except Exception as e:
                print(f"⚠️ Error saving conversation log: {e}")

        farewell_message = (
            f"{s.get('farewell_title')}\n\n"
            f"{s.get('farewell_summary')}\n"
            f"• {s.get('farewell_character')}: {char_name}\n"
            f"• {s.get('farewell_final_fate_points')}: {final_fp}\n"
            f"• {s.get('farewell_session_id')}: {session_id}\n\n"
            f"{s.get('farewell_thanks')}"
        )

        self._reset_game_state()
        return APIResponse(
            success=True,
            message=s.get('game_ended_successfully'),
            data={"farewell": farewell_message.strip()},
        )

    def get_game_status(self) -> APIResponse:
        """Gets current game status."""
        status_data = {
            "active": self.game_active,
            "session_id": self.current_session,
            "system": "FATE Core",
            "world_loaded": self.world_data is not None,
            "world_name": (self.world_data.get("world", {}).get("name", None) if self.world_data else None),
            "character_name": None,
            "fate_points": None,
            "scene": None,
            "language": self.language
        }
        if self.game_active and self.current_game_state:
            char = self.current_game_state.player_character
            if char:
                status_data["character_name"] = char.name
                status_data["fate_points"] = char.fate_points
            current_location = self.current_game_state.get_current_location()
            if current_location:
                status_data["scene"] = current_location.name

        return APIResponse(success=True, message=self.strings.get('game_status_message'), data=status_data)

    # Private Helper Methods
    def _auto_load_world(self):
        self.world_data = self._load_world_data()
        if self.world_data:
            print(f"✅ World data loaded from default path.")
        else:
            print("⚠️ No world file found in any expected location.")

    def _load_world_data(self) -> Optional[Dict[str, Any]]:
        possible_paths = [
            "fate_game/data/current_world.json",
            "data/current_world.json",
            "current_world.json",
        ]
        for path in possible_paths:
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
        return None

    def _generate_character_data(
        self, name: str, concept: str, world_context: Dict
    ) -> Dict[str, Any]:
        try:
            world_theme = world_context.get("style", "Generic Fantasy")

            rag_aspects = self.rag_consultant.get_aspect_examples(world_theme)
            creation_rules = self.rag_consultant.get_character_creation_rules()

            trouble_options = [
                "Can't Resist a Challenge",
                "Haunted by the Past",
                "Too Curious for Their Own Good",
                "Loyalty Above All Else",
            ]
            if "magic" in world_theme.lower():
                trouble_options.append("Magic Always Comes with a Price")
            trouble = random.choice(trouble_options)

            additional_aspects = (
                rag_aspects if rag_aspects else ["Quick Thinking", "Loyal Friend"]
            )[:3]

            skills = self._generate_skills(concept)
            stunts = self._generate_stunts(concept, skills)

            return {
                "name": name,
                "high_concept": concept,
                "trouble": trouble,
                "aspects": additional_aspects,
                "skills": skills,
                "stunts": stunts,
                "fate_points": creation_rules.get("starting_points", 3),
                "refresh": creation_rules.get("refresh", 3),
                "stress": {"physical": [False, False], "mental": [False, False]},
                "consequences": {},
            }
        except Exception as e:
            raise ValueError(f"Failed to generate character: {str(e)}")

    def _generate_skills(self, concept: str) -> Dict[str, int]:
        skills = {}
        concept_lower = concept.lower()
        if any(word in concept_lower for word in ["warrior", "fighter"]):
            skills = {
                "Fight": 3,
                "Athletics": 2,
                "Notice": 2,
                "Will": 1,
                "Rapport": 1,
                "Investigate": 1,
            }
        elif any(word in concept_lower for word in ["diplomat", "leader"]):
            skills = {
                "Rapport": 3,
                "Notice": 2,
                "Will": 2,
                "Fight": 1,
                "Athletics": 1,
                "Investigate": 1,
            }
        elif any(word in concept_lower for word in ["detective", "scholar"]):
            skills = {
                "Investigate": 3,
                "Notice": 2,
                "Rapport": 2,
                "Will": 1,
                "Fight": 1,
                "Athletics": 1,
            }
        else:
            skills = {
                "Notice": 3,
                "Fight": 2,
                "Athletics": 2,
                "Rapport": 1,
                "Will": 1,
                "Investigate": 1,
            }
        return skills

    def _generate_stunts(self, concept: str, skills: Dict[str, int]) -> List[str]:
        stunts = []
        top_skills = sorted(skills.items(), key=lambda x: x[1], reverse=True)[:2]
        for skill_name, rating in top_skills:
            if rating >= 3:
                stunts.append(
                    f"Expertise in {skill_name}: +2 to {skill_name} when acting according to your nature."
                )
        if not stunts:
            stunts.append("Quick Reflexes: +2 to Athletics when reacting quickly.")
        return stunts[:2]

    def _get_fate_context(self, user_input: str) -> str:
        try:
            if FATE_IMPORTS_OK:
                results = query_fate_rules(user_input, n_results=1)
                if results:
                    return results[0].get("content", "")[:200] + "..."
            return ""
        except Exception:
            return ""

    def _generate_narrative_response(self, user_input: str, fate_context: str) -> str:
        try:
            if self.narrator and self.current_game_state:
                situation = self._get_current_situation()
                outcome, updates = self.narrator.resolve_action(
                    user_input, situation, language=self.language
                )
                self._apply_updates(updates)
                return outcome
            return self._simple_narrative_response(user_input, fate_context)
        except Exception as e:
            print(f"Error generating narrative response: {e}")
            return self._simple_narrative_response(user_input, fate_context)

    def _simple_narrative_response(self, user_input: str, fate_context: str) -> str:
        scene_name = (
            self.current_game_state.get_current_location().name
            if self.current_game_state and self.current_game_state.get_current_location()
            else self.strings.get('unknown_place', default="an unknown place")
        )
        # This is a fallback and should also be internationalized, but it's less critical
        # For now, we leave it simple. A full i18n of this part would require more logic.
        response = f"You perform the action: '{user_input}'. The narrator considers the FATE rules and responds appropriately."
        if fate_context:
            response += f"\n\n📚 FATE Context: {fate_context}"
        return response

    def _get_situation_parts(self, location) -> List[str]:
        s = self.strings
        parts = [
            s.get('situation_review_title'),
            "",
            f"**{s.get('situation_review_world')}:** {self.current_game_state.world_name}",
            f"**{s.get('situation_review_location')}:** {location.name}",
            f"**{s.get('situation_review_description')}:** {location.description}",
        ]
        if location.aspects:
            parts.extend(
                [f"**{s.get('situation_review_location_aspects')}:**"] + [f"• {a}" for a in location.aspects]
            )
        if self.current_game_state.world_aspects:
            parts.extend(
                [f"**{s.get('situation_review_world_aspects')}:**"]
                + [f"• {a}" for a in self.current_game_state.world_aspects]
            )

        active_issues = self.current_game_state.get_active_issues()
        if active_issues:
            parts.extend(
                [f"**{s.get('situation_review_active_issues')}:**"]
                + [f"• **{i.name}**: {i.description}" for i in active_issues]
            )

        npcs_present = self.current_game_state.get_npcs_at_location()
        if npcs_present:
            parts.extend(
                [f"**{s.get('situation_review_npcs')}:**"]
                + [f"• **{n.name}**: {n.description}" for n in npcs_present]
            )

        char = self.current_game_state.player_character
        if char:
            parts.extend([f"**{s.get('situation_review_your_status')}:**", f"• {s.get('situation_review_your_fate_points')}: {char.fate_points}"])
        return parts

    def _build_situation_data(self, location) -> Dict[str, Any]:
        return {
            "scene": location.name,
            "description": location.description,
            "scene_aspects": location.aspects,
            "world_aspects": self.current_game_state.world_aspects,
            "npcs": [n.name for n in self.current_game_state.get_npcs_at_location()],
            "active_issues": [
                {"name": i.name, "description": i.description}
                for i in self.current_game_state.get_active_issues()
            ],
        }

    def _get_available_aspects(self, char, location) -> List[str]:
        character_aspects = [char.concept, char.trouble] + char.aspects
        scene_aspects = location.aspects if location else []
        world_aspects = self.current_game_state.world_aspects
        return character_aspects + scene_aspects + world_aspects

    def _get_aspects_display(self, char, location) -> str:
        s = self.strings
        char_aspects_display = [
            f"• {char.concept} ({s.get('character_sheet_concept')})",
            f"• {char.trouble} ({s.get('character_sheet_trouble')})",
        ] + [f"• {aspect}" for aspect in char.aspects]

        scene_aspects = location.aspects if location else []
        scene_aspects_text = chr(10).join([f"• {aspect}" for aspect in scene_aspects]) or f"• {s.get('aspects_available_no_scene')}"

        world_aspects = self.current_game_state.world_aspects
        world_aspects_text = chr(10).join([f"• {aspect}" for aspect in world_aspects]) or f"• {s.get('aspects_available_no_world')}"

        return f"""{s.get('aspects_available_title')}
**{s.get('aspects_available_character')}:**
{chr(10).join(char_aspects_display)}
**{s.get('aspects_available_scene')}:**
{scene_aspects_text}
**{s.get('aspects_available_world')}:**
{world_aspects_text}
**{s.get('character_sheet_fate_points')}:** {char.fate_points}
{s.get('aspects_available_reminder')}"""

    def _reset_game_state(self):
        self.current_session = None
        self.game_active = False
        self.current_game_state = None

    def _build_character_data(self) -> Dict[str, Any]:
        if not self.current_game_state or not self.current_game_state.player_character:
            raise ValueError("No active game state or player character available")
        char = self.current_game_state.player_character
        return {
            "name": char.name,
            "high_concept": char.concept,
            "trouble": char.trouble,
            "aspects": [char.concept, char.trouble] + char.aspects,
            "skills": char.skills,
            "stunts": getattr(char, "stunts", []),
            "fate_points": char.fate_points,
            "refresh": char.refresh,
            "stress": {"physical": char.physical_stress, "mental": char.mental_stress},
            "consequences": char.consequences,
        }

    def _get_current_situation(self) -> Dict[str, Any]:
        if not self.current_game_state:
            return {}
        current_location = self.current_game_state.get_current_location()
        player_aspects = [
            self.current_game_state.player_character.concept,
            self.current_game_state.player_character.trouble,
        ] + self.current_game_state.player_character.aspects
        return {
            "current_place": {
                "name": current_location.name,
                "description": current_location.description,
                "aspects": current_location.aspects,
            },
            "active_issues": [
                {"name": i.name, "description": i.description, "type": i.issue_type}
                for i in self.current_game_state.get_active_issues()
            ],
            "player_aspects": player_aspects,
            "world_aspects": self.current_game_state.world_aspects,
            "scene_aspects": [],
            "fate_points": self.current_game_state.player_character.fate_points,
            "session_log": getattr(self.current_game_state, "session_log", [])[-5:],
        }

    def _apply_updates(self, updates: Dict[str, Any]):
        if not self.current_game_state or not updates:
            return
        char = self.current_game_state.player_character
        if "fate_points" in updates:
            char.fate_points = updates["fate_points"]
        if "physical_stress" in updates:
            char.physical_stress = updates["physical_stress"]
        if "mental_stress" in updates:
            char.mental_stress = updates["mental_stress"]
        if "consequences" in updates:
            char.consequences.update(updates["consequences"])
        if "current_location" in updates:
            self.current_game_state.current_location_id = updates["current_location"]

    def _get_system_buttons(self) -> List[Dict[str, str]]:
        """Returns available system buttons for the current game state."""
        s = self.strings
        buttons = [
            {
                "id": "check_character",
                "label": s.get('button_char_sheet_label'),
                "description": s.get('button_char_sheet_desc'),
            },
            {
                "id": "review_situation",
                "label": s.get('button_review_sit_label'),
                "description": s.get('button_review_sit_desc'),
            },
            {
                "id": "invoke_aspect",
                "label": s.get('button_invoke_aspect_label'),
                "description": s.get('button_invoke_aspect_desc'),
            },
            {
                "id": "quit_game",
                "label": s.get('button_quit_game_label'),
                "description": s.get('button_quit_game_desc'),
            },
        ]
        return buttons

    def _format_stress_track(self, stress_track: List[bool]) -> str:
        """Formats stress track for display."""
        return " ".join(["☑" if marked else "☐" for marked in stress_track])
