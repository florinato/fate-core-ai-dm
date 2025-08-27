#!/usr/bin/env python3
"""
FATE Presenter - Simplified UI for FATE Core system.

Focuses on narrative presentation rather than complex stats.
"""

from typing import Any, Dict, List, Optional


class FATEPresenter:
    """Simplified presenter for FATE Core games."""
    
    def __init__(self):
        self.language = "English"
    
    def set_language(self, language: str):
        """Set the display language."""
        self.language = language
    
    def present_scene(self, narration: str, options: List[str], 
                     game_situation: Dict[str, Any]) -> None:
        """Present a FATE scene to the player."""
        print("\n" + "=" * 60)
        print("🎲 FATE CORE - SCENE")
        print("=" * 60)
        
        # Show current location and aspects
        current_place = game_situation.get("current_place", {})
        if current_place:
            print(f"📍 Location: {current_place.get('name', 'Unknown')}")
            if current_place.get("aspects"):
                print(f"🏷️  Location Aspects: {', '.join(current_place.get('aspects', []))}")
        
        # Show scene aspects if any
        scene_aspects = game_situation.get("scene_aspects", [])
        if scene_aspects:
            print(f"⚡ Scene Aspects: {', '.join(scene_aspects)}")
        
        print("\n" + "-" * 60)
        print(narration)
        print("-" * 60)
        
        # Show player status
        self._show_player_status(game_situation)
        
        # Show options
        print("\n🎯 What do you do?")
        for i, option in enumerate(options, 1):
            print(f"  {i}. {option}")
        
        print(f"  {len(options) + 1}. Check character sheet")
        print(f"  {len(options) + 2}. Review situation")
        print(f"  {len(options) + 3}. Invoke an aspect")
        print("  0. Quit game")
    
    def _show_player_status(self, game_situation: Dict[str, Any]) -> None:
        """Show simplified player status."""
        fate_points = game_situation.get("fate_points", 3)
        player_aspects = game_situation.get("player_aspects", [])
        
        print(f"\n💎 Fate Points: {fate_points}")
        if player_aspects:
            print(f"🏷️  Your Aspects: {', '.join(player_aspects[:3])}...")  # Show first 3
    
    def present_character_sheet(self, player_data: Dict[str, Any]) -> None:
        """Present the player's character sheet."""
        print("\n" + "=" * 60)
        print("📋 CHARACTER SHEET")
        print("=" * 60)
        
        print(f"Name: {player_data.get('nombre', 'Unknown')}")
        print(f"High Concept: {player_data.get('concepto_principal', 'Unknown')}")
        print(f"Trouble: {player_data.get('problema', 'Unknown')}")
        
        # Show additional aspects
        aspectos_adicionales = player_data.get('aspectos_adicionales', [])
        if aspectos_adicionales:
            print("\nOther Aspects:")
            for i, aspect in enumerate(aspectos_adicionales, 1):
                print(f"  {i}. {aspect}")
        
        # Show skills
        habilidades = player_data.get('habilidades', {})
        if habilidades:
            print("\nSkills:")
            # Sort skills by level (highest first)
            sorted_skills = sorted(habilidades.items(), key=lambda x: x[1], reverse=True)
            for skill, level in sorted_skills:
                print(f"  {skill}: +{level}")
        
        # Show stress and consequences
        print(f"\nFate Points: {player_data.get('puntos_destino', 0)} / {player_data.get('recarga', 3)}")
        
        estres_fisico = player_data.get('estres_fisico', [])
        estres_mental = player_data.get('estres_mental', [])
        
        if estres_fisico:
            physical_stress = "".join(["X" if box else "□" for box in estres_fisico])
            print(f"Physical Stress: {physical_stress}")
        
        if estres_mental:
            mental_stress = "".join(["X" if box else "□" for box in estres_mental])
            print(f"Mental Stress: {mental_stress}")
        
        consecuencias = player_data.get('consecuencias', [])
        if consecuencias:
            print("\nConsequences:")
            for cons in consecuencias:
                print(f"  {cons.get('severidad', 'Unknown')}: {cons.get('descripcion', 'None')}")
    
    def present_situation_review(self, game_situation: Dict[str, Any]) -> None:
        """Present a review of the current situation."""
        print("\n" + "=" * 60)
        print("🔍 SITUATION REVIEW")
        print("=" * 60)
        
        # Current location
        current_place = game_situation.get("current_place", {})
        if current_place:
            print(f"📍 Current Location: {current_place.get('name', 'Unknown')}")
            print(f"   {current_place.get('description', 'No description')}")
            if current_place.get("aspects"):
                print(f"   Aspects: {', '.join(current_place.get('aspects', []))}")
        
        # Active issues
        active_issues = game_situation.get("active_issues", [])
        if active_issues:
            print("\n🚨 Active Issues:")
            for issue in active_issues:
                print(f"   • {issue.get('name', 'Unknown Issue')}")
                print(f"     {issue.get('description', 'No description')}")
        
        # World aspects
        world_aspects = game_situation.get("world_aspects", [])
        if world_aspects:
            print(f"\n🌍 World Aspects: {', '.join(world_aspects)}")
        
        # Recent events
        session_log = game_situation.get("session_log", [])
        if session_log:
            print("\n📜 Recent Events:")
            for event in session_log[-5:]:  # Last 5 events
                print(f"   • {event}")
    
    def present_action_result(self, outcome: str, updates: Dict[str, Any]) -> None:
        """Present the result of a player action."""
        print("\n" + "-" * 60)
        print("⚡ ACTION RESULT")
        print("-" * 60)
        print(outcome)
        
        # Show any updates
        if updates.get("scene_aspects_added"):
            print(f"\n🏷️  New Scene Aspects: {', '.join(updates['scene_aspects_added'])}")
        
        if updates.get("scene_aspects_removed"):
            print(f"❌ Removed Aspects: {', '.join(updates['scene_aspects_removed'])}")
        
        if updates.get("fate_points_change"):
            change = updates["fate_points_change"]
            if change > 0:
                print(f"💎 Gained {change} Fate Point(s)")
            elif change < 0:
                print(f"💎 Spent {abs(change)} Fate Point(s)")
        
        if updates.get("new_complications"):
            print(f"⚠️  New Complications: {', '.join(updates['new_complications'])}")
        
        if updates.get("issue_progress"):
            print(f"📈 Issue Progress: {updates['issue_progress']}")
    
    def present_npc_dialogue(self, npc_name: str, dialogue: str, 
                           npc_data: Optional[Dict[str, Any]] = None) -> None:
        """Present NPC dialogue."""
        print(f"\n💬 {npc_name}: \"{dialogue}\"")
        
        if npc_data and npc_data.get("aspects"):
            print(f"   (Aspects: {', '.join(npc_data['aspects'][:2])}...)")
    
    def present_compel_suggestion(self, compel_text: str) -> bool:
        """Present a compel suggestion and get player response."""
        print("\n" + "⚡" * 30)
        print("🎭 COMPEL OPPORTUNITY")
        print("⚡" * 30)
        print(compel_text)
        print("\nAccept this compel for a Fate Point?")
        print("1. Accept (gain 1 Fate Point)")
        print("2. Refuse (spend 1 Fate Point)")
        
        while True:
            try:
                choice = input("\nYour choice (1-2): ").strip()
                if choice == "1":
                    print("✅ Compel accepted! You gain 1 Fate Point.")
                    return True
                elif choice == "2":
                    print("❌ Compel refused. You spend 1 Fate Point.")
                    return False
                else:
                    print("Please enter 1 or 2.")
            except (ValueError, KeyboardInterrupt):
                print("Please enter 1 or 2.")
    
    def get_player_input(self, prompt: str = "Enter your choice: ") -> str:
        """Get input from the player."""
        try:
            return input(f"\n{prompt}").strip()
        except KeyboardInterrupt:
            return "0"  # Quit
    
    def present_error(self, error_message: str) -> None:
        """Present an error message."""
        print(f"\n❌ Error: {error_message}")
    
    def present_game_over(self, reason: str = "Game ended") -> None:
        """Present game over screen."""
        print("\n" + "=" * 60)
        print("🎭 GAME OVER")
        print("=" * 60)
        print(reason)
        print("\nThank you for playing FATE Core!")
        print("=" * 60)
    
    def present_welcome(self) -> None:
        """Present welcome screen."""
        print("\n" + "🎲" * 30)
        print("   WELCOME TO FATE CORE")
        print("   AI Dungeon Master")
        print("🎲" * 30)
        print("\nA collaborative storytelling experience")
        print("powered by artificial intelligence.")
        print("\nIn FATE, you are the hero of your own story.")
        print("Your aspects define who you are.")
        print("Your choices shape the narrative.")
        print("\nLet's begin your adventure...")
    
    def clear_screen(self) -> None:
        """Clear the screen (simple version)."""
        print("\n" * 3)  # Just add some space