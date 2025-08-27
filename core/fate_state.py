#!/usr/bin/env python3
"""
FATE Game State - Manages the state of a FATE Core game session.

Unlike traditional RPGs, FATE state focuses on:
- Character aspects and fate points
- Scene aspects and zones
- Issues and their progression
- Narrative elements rather than physical inventory
"""

import json
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional


@dataclass
class FATECharacter:
    """Represents a FATE character with aspects, skills, and stress."""
    name: str
    concept: str  # High concept aspect
    trouble: str  # Trouble aspect
    aspects: List[str] = field(default_factory=list)  # Additional aspects
    skills: Dict[str, int] = field(default_factory=dict)  # Skill name -> rating
    fate_points: int = 3
    refresh: int = 3
    physical_stress: List[bool] = field(default_factory=lambda: [False, False])  # 2 boxes default
    mental_stress: List[bool] = field(default_factory=lambda: [False, False])   # 2 boxes default
    consequences: Dict[str, str] = field(default_factory=dict)  # severity -> aspect
    
    def get_stress_boxes(self, stress_type: str = "physical") -> List[bool]:
        """Get stress boxes for physical or mental stress."""
        if stress_type == "physical":
            return self.physical_stress
        elif stress_type == "mental":
            return self.mental_stress
        return []
    
    def take_stress(self, amount: int, stress_type: str = "physical") -> bool:
        """Take stress, return True if successful, False if taken out."""
        stress_track = self.get_stress_boxes(stress_type)
        
        # Try to mark stress boxes
        for i in range(len(stress_track)):
            if not stress_track[i] and (i + 1) >= amount:
                stress_track[i] = True
                return True
        
        # If can't take stress, need consequences or taken out
        return False
    
    def clear_stress(self, stress_type: str = "physical"):
        """Clear all stress of given type."""
        if stress_type == "physical":
            self.physical_stress = [False] * len(self.physical_stress)
        elif stress_type == "mental":
            self.mental_stress = [False] * len(self.mental_stress)


@dataclass
class FATEScene:
    """Represents a FATE scene with aspects and zones."""
    name: str
    description: str
    aspects: List[str] = field(default_factory=list)  # Scene aspects
    zones: List[str] = field(default_factory=list)    # Physical zones if needed
    npcs_present: List[str] = field(default_factory=list)  # NPC IDs
    active: bool = True
    scene_type: str = "exploration"  # exploration, conflict, contest, challenge

    def add_aspect(self, aspect: str):
        """Add an aspect to the scene."""
        if aspect not in self.aspects:
            self.aspects.append(aspect)

    def remove_aspect(self, aspect: str):
        """Remove an aspect from the scene."""
        if aspect in self.aspects:
            self.aspects.remove(aspect)


@dataclass
class FATEIssue:
    """Represents a world issue (current or impending)."""
    name: str
    description: str
    issue_type: str  # "current" or "impending"
    status: str = "active"  # active, escalating, resolved
    related_faces: List[str] = field(default_factory=list)  # NPC IDs
    related_places: List[str] = field(default_factory=list)  # Location IDs
    story_hooks: List[str] = field(default_factory=list)
    progress: int = 0  # 0-100, how much progress made on resolving


@dataclass
class FATENPC:
    """Represents an important NPC (Face) in FATE."""
    id: str
    name: str
    description: str
    motivation: str
    aspects: List[str] = field(default_factory=list)
    skills: Dict[str, int] = field(default_factory=dict)
    related_issues: List[str] = field(default_factory=list)
    relationship_to_pc: str = "neutral"  # ally, enemy, neutral, complicated
    last_interaction: Optional[str] = None


@dataclass
class FATEPlace:
    """Represents a significant place in FATE."""
    id: str
    name: str
    description: str
    aspects: List[str] = field(default_factory=list)  # Location aspects
    connections: List[str] = field(default_factory=list)  # Connected place IDs
    story_potential: str = ""
    visited: bool = False


class FATEGameState:
    """Manages the complete state of a FATE game session."""
    
    def __init__(self, world_data: Dict[str, Any] = None):
        # Core game info
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.world_name = "Unknown World"
        self.world_aspects = []
        self.language = "es"  # Default language
        
        # Player character
        self.player_character: Optional[FATECharacter] = None
        
        # Current scene
        self.current_scene: Optional[FATEScene] = None
        self.current_location_id: Optional[str] = None
        
        # World elements
        self.issues: Dict[str, FATEIssue] = {}
        self.npcs: Dict[str, FATENPC] = {}
        self.places: Dict[str, FATEPlace] = {}
        
        # Game history
        self.session_log: List[str] = []
        self.completed_scenes: List[str] = []
        self.major_events: List[str] = []
        
        # Load world data if provided
        if world_data:
            self.load_world_data(world_data)
    
    def load_world_data(self, world_data: Dict[str, Any]):
        """Load world data from FATE Director output."""
        # World info
        world_info = world_data.get("world", {})
        self.world_name = world_info.get("name", "Unknown World")
        self.world_aspects = world_info.get("world_aspects", [])
        
        # Load FATE elements
        fate_elements = world_data.get("fate_elements", {})
        
        # Load issues
        for issue_data in fate_elements.get("issues", []):
            issue = FATEIssue(
                name=issue_data.get("name", "Unknown Issue"),
                description=issue_data.get("description", ""),
                issue_type=issue_data.get("type", "current"),
                story_hooks=issue_data.get("story_hooks", [])
            )
            self.issues[issue.name] = issue
        
        # Load NPCs (faces)
        for npc_data in fate_elements.get("faces", []):
            npc = FATENPC(
                id=npc_data.get("id", "unknown_npc"),
                name=npc_data.get("name", "Unknown NPC"),
                description=npc_data.get("description", ""),
                motivation=npc_data.get("motivation", "Unknown motivation"),
                aspects=npc_data.get("aspects", []),
                related_issues=[npc_data.get("related_issue", "")]
            )
            self.npcs[npc.id] = npc
        
        # Load places
        for place_data in fate_elements.get("places", []):
            place = FATEPlace(
                id=place_data.get("id", "unknown_place"),
                name=place_data.get("name", "Unknown Place"),
                description=place_data.get("description", ""),
                aspects=place_data.get("aspects", []),
                story_potential=place_data.get("story_potential", "")
            )
            self.places[place.id] = place
        
        # Set starting location
        if self.places:
            self.current_location_id = list(self.places.keys())[0]
    
    def create_player_character(self, name: str, concept: str, trouble: str, 
                              aspects: List[str] = None, skills: Dict[str, int] = None):
        """Create the player character."""
        self.player_character = FATECharacter(
            name=name,
            concept=concept,
            trouble=trouble,
            aspects=aspects or [],
            skills=skills or {}
        )
        self.log_event(f"Created character: {name}")
    
    def start_scene(self, scene_name: str, description: str, scene_type: str = "exploration"):
        """Start a new scene."""
        self.current_scene = FATEScene(
            name=scene_name,
            description=description,
            scene_type=scene_type
        )
        self.log_event(f"Started scene: {scene_name}")
    
    def end_scene(self):
        """End the current scene."""
        if self.current_scene:
            self.completed_scenes.append(self.current_scene.name)
            self.log_event(f"Completed scene: {self.current_scene.name}")
            self.current_scene = None
    
    def move_to_location(self, location_id: str):
        """Move to a different location."""
        if location_id in self.places:
            self.current_location_id = location_id
            self.places[location_id].visited = True
            self.log_event(f"Moved to: {self.places[location_id].name}")
            return True
        return False
    
    def get_current_location(self) -> Optional[FATEPlace]:
        """Get the current location."""
        if self.current_location_id:
            return self.places.get(self.current_location_id)
        return None
    
    def get_active_issues(self) -> List[FATEIssue]:
        """Get all active issues."""
        return [issue for issue in self.issues.values() if issue.status == "active"]
    
    def get_npcs_at_location(self, location_id: str = None) -> List[FATENPC]:
        """Get NPCs at the specified location (or current location)."""
        if location_id is None:
            location_id = self.current_location_id
        
        # For now, return NPCs related to issues at this location
        # This could be expanded with more sophisticated NPC placement
        location_npcs = []
        if self.current_scene:
            for npc_id in self.current_scene.npcs_present:
                if npc_id in self.npcs:
                    location_npcs.append(self.npcs[npc_id])
        
        return location_npcs
    
    def log_event(self, event: str):
        """Log an event to the session history."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.session_log.append(f"[{timestamp}] {event}")
    
    def add_major_event(self, event: str):
        """Add a major story event."""
        self.major_events.append(event)
        self.log_event(f"MAJOR EVENT: {event}")
    
    def progress_issue(self, issue_name: str, progress: int):
        """Progress an issue by the specified amount."""
        if issue_name in self.issues:
            self.issues[issue_name].progress += progress
            if self.issues[issue_name].progress >= 100:
                self.issues[issue_name].status = "resolved"
                self.add_major_event(f"Resolved issue: {issue_name}")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert game state to dictionary for saving."""
        return {
            "session_id": self.session_id,
            "world_name": self.world_name,
            "world_aspects": self.world_aspects,
            "player_character": self.player_character.__dict__ if self.player_character else None,
            "current_scene": self.current_scene.__dict__ if self.current_scene else None,
            "current_location_id": self.current_location_id,
            "issues": {k: v.__dict__ for k, v in self.issues.items()},
            "npcs": {k: v.__dict__ for k, v in self.npcs.items()},
            "places": {k: v.__dict__ for k, v in self.places.items()},
            "session_log": self.session_log,
            "completed_scenes": self.completed_scenes,
            "major_events": self.major_events
        }
    
    def save_to_file(self, filename: str):
        """Save game state to JSON file."""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)
    
    @classmethod
    def load_from_file(cls, filename: str) -> 'FATEGameState':
        """Load game state from JSON file."""
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Create new instance and populate
        state = cls()
        state.session_id = data.get("session_id", state.session_id)
        state.world_name = data.get("world_name", "Unknown World")
        state.world_aspects = data.get("world_aspects", [])
        
        # Load player character
        if data.get("player_character"):
            char_data = data["player_character"]
            state.player_character = FATECharacter(**char_data)
        
        # Load current scene
        if data.get("current_scene"):
            scene_data = data["current_scene"]
            state.current_scene = FATEScene(**scene_data)
        
        state.current_location_id = data.get("current_location_id")
        
        # Load issues, NPCs, places
        for name, issue_data in data.get("issues", {}).items():
            state.issues[name] = FATEIssue(**issue_data)
        
        for npc_id, npc_data in data.get("npcs", {}).items():
            state.npcs[npc_id] = FATENPC(**npc_data)
        
        for place_id, place_data in data.get("places", {}).items():
            state.places[place_id] = FATEPlace(**place_data)
        
        # Load history
        state.session_log = data.get("session_log", [])
        state.completed_scenes = data.get("completed_scenes", [])
        state.major_events = data.get("major_events", [])
        
        return state
