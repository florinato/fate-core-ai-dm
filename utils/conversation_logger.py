#!/usr/bin/env python3
"""
Conversation Logger - Logs conversations between player and narrator
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


class ConversationLogger:
    """Logs conversations between player and narrator for FATE games."""
    
    def __init__(self, session_id: str = None, log_dir: str = "fate_game/logs"):
        self.session_id = session_id or datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        self.log_file = self.log_dir / f"conversation_{self.session_id}.json"
        self.conversation_log: List[Dict[str, Any]] = []
        
        # Initialize log file
        self._initialize_log()
    
    def _initialize_log(self):
        """Initialize the conversation log file."""
        initial_data = {
            "session_id": self.session_id,
            "start_time": datetime.now().isoformat(),
            "game_system": "FATE Core",
            "conversation": []
        }
        
        with open(self.log_file, 'w', encoding='utf-8') as f:
            json.dump(initial_data, f, indent=2, ensure_ascii=False)
    
    def log_player_input(self, player_input: str, context: Dict[str, Any] = None):
        """Log player input."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "type": "player_input",
            "content": player_input,
            "context": context or {}
        }
        
        self.conversation_log.append(entry)
        self._save_to_file()
    
    def log_narrator_response(self, response: str, response_data: Dict[str, Any] = None):
        """Log narrator response."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "type": "narrator_response",
            "content": response,
            "data": response_data or {}
        }
        
        self.conversation_log.append(entry)
        self._save_to_file()
    
    def log_system_action(self, action: str, details: Dict[str, Any] = None):
        """Log system actions (like character sheet checks, aspect invocations, etc.)."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "type": "system_action",
            "action": action,
            "details": details or {}
        }
        
        self.conversation_log.append(entry)
        self._save_to_file()
    
    def log_game_event(self, event: str, event_data: Dict[str, Any] = None):
        """Log important game events."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "type": "game_event",
            "event": event,
            "data": event_data or {}
        }
        
        self.conversation_log.append(entry)
        self._save_to_file()
    
    def _save_to_file(self):
        """Save the current conversation log to file."""
        try:
            # Read existing data
            with open(self.log_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Update conversation
            data["conversation"] = self.conversation_log
            data["last_updated"] = datetime.now().isoformat()
            
            # Write back to file
            with open(self.log_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            print(f"Error saving conversation log: {e}")
    
    def get_conversation_summary(self) -> Dict[str, Any]:
        """Get a summary of the conversation."""
        player_inputs = [entry for entry in self.conversation_log if entry["type"] == "player_input"]
        narrator_responses = [entry for entry in self.conversation_log if entry["type"] == "narrator_response"]
        system_actions = [entry for entry in self.conversation_log if entry["type"] == "system_action"]
        
        return {
            "session_id": self.session_id,
            "total_exchanges": len(player_inputs),
            "narrator_responses": len(narrator_responses),
            "system_actions": len(system_actions),
            "duration": self._calculate_duration(),
            "log_file": str(self.log_file)
        }
    
    def _calculate_duration(self) -> str:
        """Calculate session duration."""
        if not self.conversation_log:
            return "0 minutes"
        
        start_time = datetime.fromisoformat(self.conversation_log[0]["timestamp"])
        end_time = datetime.fromisoformat(self.conversation_log[-1]["timestamp"])
        duration = end_time - start_time
        
        minutes = int(duration.total_seconds() / 60)
        return f"{minutes} minutes"
    
    def export_readable_log(self) -> str:
        """Export conversation in a human-readable format."""
        readable_log = []
        readable_log.append(f"=== FATE CORE CONVERSATION LOG ===")
        readable_log.append(f"Session ID: {self.session_id}")
        readable_log.append(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        readable_log.append("=" * 50)
        readable_log.append("")
        
        for entry in self.conversation_log:
            timestamp = datetime.fromisoformat(entry["timestamp"]).strftime("%H:%M:%S")
            
            if entry["type"] == "player_input":
                readable_log.append(f"[{timestamp}] JUGADOR: {entry['content']}")
            elif entry["type"] == "narrator_response":
                readable_log.append(f"[{timestamp}] NARRADOR: {entry['content']}")
            elif entry["type"] == "system_action":
                readable_log.append(f"[{timestamp}] SISTEMA: {entry['action']}")
            elif entry["type"] == "game_event":
                readable_log.append(f"[{timestamp}] EVENTO: {entry['event']}")
            
            readable_log.append("")
        
        return "\n".join(readable_log)
    
    def save_readable_log(self) -> str:
        """Save a human-readable version of the log."""
        readable_content = self.export_readable_log()
        readable_file = self.log_dir / f"conversation_{self.session_id}_readable.txt"
        
        with open(readable_file, 'w', encoding='utf-8') as f:
            f.write(readable_content)
        
        return str(readable_file)