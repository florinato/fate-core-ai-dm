#!/usr/bin/env python3
"""
FATE Director - World generation specifically designed for FATE Core system.

Instead of physical maps, creates narrative frameworks with:
- Issues (world problems)
- Faces (important NPCs)  
- Places (significant locations with aspects)
- Collaborative world-building elements
"""

import json
import os
import re
import time
from typing import Any, Dict, List, Optional

import yaml

from ai.ai_factory import get_ai_provider
from ai.ai_provider_interface import AIProviderInterface

# Import FATE RAG system for rules knowledge
try:
    from core.rag_manager import get_fate_context_for_dm, query_fate_rules

    RAG_AVAILABLE = True
except ImportError:
    RAG_AVAILABLE = False


class FATEDirector:
    """
    FATE-specific world director that creates narrative frameworks
    instead of physical maps, following FATE Core world-building principles.
    """

    def __init__(self, provider: AIProviderInterface, manifest_path: str):
        print("--- FATE Director Agent Initialized ---")
        self.provider = provider

        try:
            with open(manifest_path, "r", encoding="utf-8") as f:
                self.manifest = yaml.safe_load(f)
            print(f"  -> Successfully loaded manifest: '{manifest_path}'")
        except FileNotFoundError:
            print(f"FATAL ERROR: Manifest file not found at '{manifest_path}'")
            raise

        # Extract manifest data
        self.world_id = self.manifest.get("world_id", "unnamed_world")
        self.world_name = self.manifest.get("world_name", "A New World")
        self.language = self.manifest.get("language", "English")

        inspiration = self.manifest.get("high_level_inspiration", {})
        self.core_concept = inspiration.get("core_concept", "A mysterious world.")

        self.narrative_bible = self.manifest.get("narrative_bible", {})

        # FATE-specific structures
        self.issues: List[Dict[str, Any]] = []  # Current and impending issues
        self.faces: Dict[str, Dict[str, Any]] = {}  # Important NPCs
        self.places: Dict[str, Dict[str, Any]] = {}  # Significant locations
        self.aspects: List[str] = []  # World aspects
        self.quests: List[Dict[str, Any]] = []  # FATE scenarios

    def _get_fate_context(self, situation: str) -> str:
        """Get FATE-specific context for world building."""
        if not RAG_AVAILABLE:
            return ""

        try:
            context = get_fate_context_for_dm(f"world building {situation}")
            return context if context else ""
        except Exception as e:
            print(f"[WARNING] Error getting FATE context: {e}")
            return ""

    def _generate_and_validate_json(
        self, prompt: str, expected_keys: List[str], max_attempts: int = 3
    ) -> Optional[Dict]:
        """Generate and validate JSON from AI with FATE context."""
        for attempt in range(max_attempts):
            print(f"  -> AI Call (Attempt {attempt + 1}/{max_attempts})")
            try:
                response_text = self.provider.generate_text(
                    prompt, temperature=0.75, max_tokens=2000
                )
                time.sleep(2)

                # Extract JSON from response
                match = re.search(
                    r"```(?:json)?\s*(\{.*?\})\s*```", response_text, re.DOTALL
                )
                if match:
                    json_str = match.group(1)
                else:
                    json_str = re.search(r"\{.*?\}", response_text, re.DOTALL).group(0)

                # Clean up JSON
                json_str = re.sub(r",\s*([\}\]])", r"\1", json_str)
                generated_json = json.loads(json_str)

                # Validate required keys
                if not isinstance(generated_json, dict):
                    raise ValueError("Response is not a dictionary")

                missing_keys = [
                    key for key in expected_keys if key not in generated_json
                ]
                if missing_keys:
                    raise ValueError(f"Missing required keys: {missing_keys}")

                print("    -> AI Response Validated.")
                return generated_json

            except Exception as e:
                print(f"    -> AI generation failed: {e}")
                if attempt == max_attempts - 1:
                    print(f"  -> CRITICAL: Failed after {max_attempts} attempts.")
                    return None

        return None

    def create_fate_world(self):
        """Create a complete FATE world following the game's structure."""
        print("\n--- Starting FATE World Creation ---")

        # Get FATE world-building context
        fate_context = self._get_fate_context(
            "creating game setting issues faces places"
        )

        # Create world in FATE order
        self._create_world_aspects()
        self._create_current_issues()
        self._create_impending_issues()
        self._create_faces()
        self._create_places()
        self._create_scenarios()

        print("\n--- FATE World Creation Complete ---")

    def _create_world_aspects(self):
        """Create 2-3 world aspects that define the setting."""
        print("\n[Stage 1] Creating World Aspects...")

        fate_context = self._get_fate_context("world aspects setting creation")

        prompt = f"""You are creating a FATE Core game world. {fate_context}

**Core Concept:** {self.core_concept}
**Narrative Bible:** {self.narrative_bible.get('synopsis', 'Not specified')}
**Language:** Respond in {self.language}

**Task:** Create 2-3 world aspects that define this setting. World aspects should be:
- Broad enough to apply to many situations
- Specific enough to be interesting
- True statements about the world
- Usable for both invoke and compel

**Examples of good world aspects:**
- "Magic Comes at a Price"
- "The Empire's Reach is Long"
- "Everyone Has Secrets"

**JSON Format:**
{{
    "aspects": [
        {{"name": "Aspect Name", "description": "Why this aspect matters to the world"}},
        {{"name": "Another Aspect", "description": "How this shapes the setting"}}
    ]
}}"""

        result = self._generate_and_validate_json(prompt, ["aspects"])
        if result:
            for aspect_data in result.get("aspects", []):
                self.aspects.append(aspect_data.get("name", "Unknown Aspect"))
            print(f"  -> Created {len(self.aspects)} world aspects")

    def _create_current_issues(self):
        """Create current issues - problems happening now."""
        print("\n[Stage 2] Creating Current Issues...")

        fate_context = self._get_fate_context("current issues problems conflicts")

        prompt = f"""You are creating current issues for a FATE Core world. {fate_context}

**World Context:**
- Core Concept: {self.core_concept}
- World Aspects: {', '.join(self.aspects)}
- Setting: {self.narrative_bible.get('synopsis', 'Not specified')}
**Language:** {self.language}

**Task:** Create 2 current issues - problems that are happening RIGHT NOW in the world.
Current issues should be:
- Active problems affecting people now
- Something PCs can get involved in immediately
- Connected to the world aspects
- Specific enough to drive stories

**JSON Format:**
{{
    "current_issues": [
        {{
            "name": "Issue Name",
            "description": "What's happening now",
            "who_cares": "Who is affected by this",
            "story_hooks": ["Hook 1", "Hook 2"]
        }}
    ]
}}"""

        result = self._generate_and_validate_json(prompt, ["current_issues"])
        if result:
            for issue in result.get("current_issues", []):
                issue["type"] = "current"
                self.issues.append(issue)
            print(
                f"  -> Created {len([i for i in self.issues if i.get('type') == 'current'])} current issues"
            )

    def _create_impending_issues(self):
        """Create impending issues - problems that will happen if not stopped."""
        print("\n[Stage 3] Creating Impending Issues...")

        fate_context = self._get_fate_context("impending issues future threats")

        prompt = f"""You are creating impending issues for a FATE Core world. {fate_context}

**World Context:**
- Core Concept: {self.core_concept}
- World Aspects: {', '.join(self.aspects)}
- Current Issues: {[i.get('name') for i in self.issues if i.get('type') == 'current']}
**Language:** {self.language}

**Task:** Create 1-2 impending issues - problems that WILL happen if not prevented.
Impending issues should be:
- Future threats that haven't happened yet
- Preventable by PC action
- More serious than current issues
- Connected to current issues or world aspects

**JSON Format:**
{{
    "impending_issues": [
        {{
            "name": "Issue Name", 
            "description": "What will happen if not stopped",
            "trigger": "What would cause this to happen",
            "consequences": "What happens if this comes to pass"
        }}
    ]
}}"""

        result = self._generate_and_validate_json(prompt, ["impending_issues"])
        if result:
            for issue in result.get("impending_issues", []):
                issue["type"] = "impending"
                self.issues.append(issue)
            print(
                f"  -> Created {len([i for i in self.issues if i.get('type') == 'impending'])} impending issues"
            )

    def _create_faces(self):
        """Create faces - important NPCs tied to issues."""
        print("\n[Stage 4] Creating Faces...")

        fate_context = self._get_fate_context("important NPCs faces characters")

        # Create faces for each issue
        for issue in self.issues:
            print(f"  -> Creating face for issue: {issue.get('name')}")

            prompt = f"""You are creating an important NPC (a "Face") for a FATE Core world. {fate_context}

**World Context:**
- Core Concept: {self.core_concept}
- World Aspects: {', '.join(self.aspects)}
**Language:** {self.language}

**Issue to Address:** {issue.get('name')} - {issue.get('description')}

**Task:** Create an important NPC connected to this issue. This NPC should be:
- Directly involved in or affected by the issue
- Someone PCs will interact with
- Have clear motivations and goals
- Memorable and distinctive

**JSON Format:**
{{
    "name": "NPC Name",
    "description": "Physical and personality description", 
    "motivation": "What they want",
    "connection_to_issue": "How they relate to the issue",
    "aspects": ["NPC Aspect 1", "NPC Aspect 2"],
    "dialogue_style": "How they speak and act"
}}"""

            result = self._generate_and_validate_json(
                prompt, ["name", "description", "motivation"]
            )
            if result:
                npc_id = f"face_{result['name'].lower().replace(' ', '_')}"
                result["id"] = npc_id
                result["related_issue"] = issue.get("name")
                result["status"] = "neutral"  # For compatibility
                result["hp"] = 100  # Default values for game system
                result["attack"] = 10
                result["xp"] = 50
                self.faces[npc_id] = result

    def _create_places(self):
        """Create places - significant locations with aspects."""
        print("\n[Stage 5] Creating Places...")

        fate_context = self._get_fate_context("important locations places aspects")

        # Create 3-5 significant places
        num_places = min(5, len(self.issues) + 2)

        prompt = f"""You are creating significant places for a FATE Core world. {fate_context}

**World Context:**
- Core Concept: {self.core_concept}
- World Aspects: {', '.join(self.aspects)}
- Issues: {[i.get('name') for i in self.issues]}
**Language:** {self.language}

**Task:** Create {num_places} significant places. Each place should be:
- Important to the story or issues
- Have 1-2 location aspects
- Be somewhere PCs will visit
- Connected to the world's themes

**JSON Format:**
{{
    "places": [
        {{
            "name": "Place Name",
            "description": "What this place is like",
            "aspects": ["Location Aspect 1", "Location Aspect 2"],
            "connections": "How this connects to issues or other places",
            "story_potential": "What could happen here"
        }}
    ]
}}"""

        result = self._generate_and_validate_json(prompt, ["places"])
        if result:
            for place_data in result.get("places", []):
                place_id = f"place_{place_data['name'].lower().replace(' ', '_')}"
                place_data["id"] = place_id
                place_data["type"] = "significant"
                place_data["tags"] = place_data.get("aspects", [])
                # Create connections dict for compatibility
                place_data["connections"] = {}
                self.places[place_id] = place_data
            print(f"  -> Created {len(self.places)} significant places")

    def _create_scenarios(self):
        """Create FATE scenarios (quests) based on issues."""
        print("\n[Stage 6] Creating Scenarios...")

        fate_context = self._get_fate_context("scenarios adventures story arcs")

        # Create one scenario per current issue
        current_issues = [i for i in self.issues if i.get("type") == "current"]

        for issue in current_issues:
            print(f"  -> Creating scenario for: {issue.get('name')}")

            # Find related face
            related_face = None
            for face_id, face_data in self.faces.items():
                if face_data.get("related_issue") == issue.get("name"):
                    related_face = face_data
                    break

            prompt = f"""You are creating a FATE Core scenario. {fate_context}

**World Context:**
- Core Concept: {self.core_concept}
- World Aspects: {', '.join(self.aspects)}
**Language:** {self.language}

**Issue:** {issue.get('name')} - {issue.get('description')}
**Related NPC:** {related_face.get('name') if related_face else 'None specified'}

**Task:** Create a 3-scene scenario addressing this issue. Each scene should:
- Have a clear goal for the PCs
- Present meaningful choices
- Connect to the overall issue

**JSON Format:**
{{
    "title": "Scenario Title",
    "description": "What this scenario is about",
    "starting_npc_id": "{related_face.get('id') if related_face else 'unknown'}",
    "steps": [
        {{
            "id": "scene_1",
            "description": "What happens in this scene",
            "objective": {{"type": "investigation", "id": "discover_truth"}},
            "scene_aspects": ["Temporary Aspect 1", "Temporary Aspect 2"]
        }}
    ]
}}"""

            result = self._generate_and_validate_json(
                prompt, ["title", "description", "steps"]
            )
            if result:
                scenario_id = f"scenario_{result['title'].lower().replace(' ', '_')}"
                result["id"] = scenario_id
                result["related_issue"] = issue.get("name")
                self.quests.append(result)

    def assemble_fate_world(self, output_path: str):
        """Assemble the final FATE world data."""
        print("\n--- Assembling FATE World File ---")

        # Convert places to locations format for compatibility
        locations = []
        for place_id, place_data in self.places.items():
            location = {
                "id": place_id,
                "world_id": self.world_id,
                "name": place_data.get("name"),
                "description": place_data.get("description"),
                "type": "significant",
                "tags": place_data.get("aspects", []),
                "connections": {},
                "aspects": place_data.get("aspects", []),
                "story_potential": place_data.get("story_potential", ""),
            }
            locations.append(location)

        # Convert faces to NPC templates
        npc_templates = list(self.faces.values())

        final_data = {
            "world": {
                "id": self.world_id,
                "name": self.world_name,
                "style": self.core_concept,
                "lore": self.narrative_bible.get("synopsis", ""),
                "language": self.language,
                "system": "FATE Core",
                "starting_location_id": (
                    list(self.places.keys())[0] if self.places else "default_location"
                ),
                "world_aspects": self.aspects,
            },
            "fate_elements": {
                "issues": self.issues,
                "faces": list(self.faces.values()),
                "places": list(self.places.values()),
                "world_aspects": self.aspects,
            },
            "locations": locations,
            "npc_templates": npc_templates,
            "quests": self.quests,
            "item_templates": [],  # FATE focuses less on items
        }

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(final_data, f, indent=2, ensure_ascii=False)

        print(f"\n--- SUCCESS! FATE World '{output_path}' generated ---")
        print(f"📊 World Summary:")
        print(f"  - World Aspects: {len(self.aspects)}")
        print(
            f"  - Issues: {len(self.issues)} ({len([i for i in self.issues if i.get('type') == 'current'])} current, {len([i for i in self.issues if i.get('type') == 'impending'])} impending)"
        )
        print(f"  - Faces: {len(self.faces)}")
        print(f"  - Places: {len(self.places)}")
        print(f"  - Scenarios: {len(self.quests)}")


if __name__ == "__main__":
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(os.path.dirname(script_dir))

        MANIFEST_FILE = os.path.join(project_root, "manifests", "manifest_world.yaml")
        OUTPUT_FILE = os.path.join(project_root, "data", "fate_world_generated.json")

        ai_provider = get_ai_provider()

        director = FATEDirector(provider=ai_provider, manifest_path=MANIFEST_FILE)
        director.create_fate_world()
        director.assemble_fate_world(output_path=OUTPUT_FILE)

    except Exception as e:
        import traceback

        print(f"\nAN UNEXPECTED ERROR OCCURRED: {e}")
        traceback.print_exc()
