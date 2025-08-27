#!/usr/bin/env python3
"""
FATE Image Generator
Generates images for FATE Core scenes, characters, and situations
"""

import os
import random
import re
import shutil
from pathlib import Path
from typing import Any, Dict, Optional

try:
    from gradio_client import Client
    from PIL import Image
    GRADIO_AVAILABLE = True
except ImportError:
    GRADIO_AVAILABLE = False
    print("Warning: gradio_client not available. Install with: pip install gradio_client pillow")


class FATEImageGenerator:
    """Image generator for FATE Core game elements"""
    
    def __init__(self, output_dir: str = "fate_generated_images"):
        self.output_dir = output_dir
        self.ensure_output_directory()
    
    def ensure_output_directory(self):
        """Ensure output directory exists"""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
    
    def generate_character_portrait(self, character_data: Dict[str, Any], session_id: str = "default") -> Optional[str]:
        """Generate a portrait for a FATE character"""
        if not GRADIO_AVAILABLE:
            print("Gradio not available for image generation")
            return None
        
        try:
            # Build character prompt from FATE data
            name = character_data.get('name', 'Unknown Hero')
            high_concept = character_data.get('high_concept', 'Adventurer')
            trouble = character_data.get('trouble', 'Gets into trouble')
            
            # Create artistic prompt
            prompt = self._build_character_prompt(name, high_concept, trouble)
            
            # Generate image
            image_path = self._generate_image_with_gradio(
                prompt=prompt,
                filename=f"character_{self._safe_filename(name)}",
                session_id=session_id,
                image_type="character"
            )
            
            return image_path
            
        except Exception as e:
            print(f"Error generating character portrait: {e}")
            return None
    
    def generate_scene_image(self, scene_data: Dict[str, Any], session_id: str = "default") -> Optional[str]:
        """Generate an image for a FATE scene"""
        if not GRADIO_AVAILABLE:
            print("Gradio not available for image generation")
            return None
        
        try:
            scene_name = scene_data.get('scene', 'Unknown Scene')
            description = scene_data.get('description', 'A mysterious location')
            aspects = scene_data.get('scene_aspects', [])
            
            # Build scene prompt
            prompt = self._build_scene_prompt(scene_name, description, aspects)
            
            # Generate image
            image_path = self._generate_image_with_gradio(
                prompt=prompt,
                filename=f"scene_{self._safe_filename(scene_name)}",
                session_id=session_id,
                image_type="scene"
            )
            
            return image_path
            
        except Exception as e:
            print(f"Error generating scene image: {e}")
            return None
    
    def generate_situation_image(self, situation_data: Dict[str, Any], session_id: str = "default") -> Optional[str]:
        """Generate an image for the current situation"""
        if not GRADIO_AVAILABLE:
            print("Gradio not available for image generation")
            return None
        
        try:
            scene = situation_data.get('scene', 'Unknown Location')
            summary = situation_data.get('summary', 'An interesting situation unfolds')
            npcs = situation_data.get('npcs', [])
            
            # Build situation prompt
            prompt = self._build_situation_prompt(scene, summary, npcs)
            
            # Generate image
            image_path = self._generate_image_with_gradio(
                prompt=prompt,
                filename=f"situation_{self._safe_filename(scene)}",
                session_id=session_id,
                image_type="situation"
            )
            
            return image_path
            
        except Exception as e:
            print(f"Error generating situation image: {e}")
            return None
    
    def generate_aspect_visualization(self, aspect_name: str, context: str = "", session_id: str = "default") -> Optional[str]:
        """Generate a visual representation of a FATE aspect"""
        if not GRADIO_AVAILABLE:
            print("Gradio not available for image generation")
            return None
        
        try:
            # Build aspect prompt
            prompt = self._build_aspect_prompt(aspect_name, context)
            
            # Generate image
            image_path = self._generate_image_with_gradio(
                prompt=prompt,
                filename=f"aspect_{self._safe_filename(aspect_name)}",
                session_id=session_id,
                image_type="aspect"
            )
            
            return image_path
            
        except Exception as e:
            print(f"Error generating aspect visualization: {e}")
            return None
    
    def _build_character_prompt(self, name: str, high_concept: str, trouble: str) -> str:
        """Build prompt for character portrait"""
        base_style = "fantasy character portrait, detailed digital art, heroic pose"
        
        # Translate FATE concepts to visual descriptions
        concept_visual = self._concept_to_visual(high_concept)
        trouble_visual = self._trouble_to_visual(trouble)
        
        prompt = f"{base_style}, {concept_visual}, {trouble_visual}, dramatic lighting, fantasy RPG style"
        
        return prompt
    
    def _build_scene_prompt(self, scene_name: str, description: str, aspects: list) -> str:
        """Build prompt for scene image"""
        base_style = "fantasy landscape, detailed environment art, atmospheric"
        
        # Clean and enhance description
        scene_visual = description[:200]  # Limit length
        
        # Add aspects as visual elements
        aspect_visuals = []
        for aspect in aspects[:3]:  # Limit to 3 aspects
            aspect_visuals.append(self._aspect_to_visual(aspect))
        
        aspects_text = ", ".join(aspect_visuals) if aspect_visuals else ""
        
        prompt = f"{base_style}, {scene_visual}, {aspects_text}, cinematic composition, fantasy RPG environment"
        
        return prompt
    
    def _build_situation_prompt(self, scene: str, summary: str, npcs: list) -> str:
        """Build prompt for situation image"""
        base_style = "fantasy scene with characters, dynamic composition, storytelling art"
        
        # Scene context
        scene_context = f"set in {scene}"
        
        # Add NPCs if present
        npc_context = ""
        if npcs:
            npc_count = min(len(npcs), 3)  # Limit to 3 NPCs
            npc_context = f"featuring {npc_count} characters interacting"
        
        # Summary context (shortened)
        summary_context = summary[:150] if summary else "an interesting encounter"
        
        prompt = f"{base_style}, {scene_context}, {npc_context}, {summary_context}, fantasy RPG illustration"
        
        return prompt
    
    def _build_aspect_prompt(self, aspect_name: str, context: str) -> str:
        """Build prompt for aspect visualization"""
        base_style = "symbolic representation, fantasy art, mystical energy"
        
        # Convert aspect to visual metaphor
        aspect_visual = self._aspect_to_visual(aspect_name)
        
        context_text = context[:100] if context else ""
        
        prompt = f"{base_style}, {aspect_visual}, {context_text}, magical aura, FATE Core aspect visualization"
        
        return prompt
    
    def _concept_to_visual(self, concept: str) -> str:
        """Convert FATE high concept to visual description"""
        concept_lower = concept.lower()
        
        visual_mappings = {
            'warrior': 'armored warrior with sword',
            'mage': 'robed spellcaster with magical staff',
            'rogue': 'stealthy figure in dark clothing',
            'noble': 'well-dressed aristocrat',
            'scholar': 'learned person with books',
            'adventurer': 'travel-worn explorer with gear',
            'knight': 'noble knight in shining armor',
            'detective': 'investigator with keen eyes',
            'pilot': 'aviator with flight gear',
            'soldier': 'military uniform and weapons'
        }
        
        for key, visual in visual_mappings.items():
            if key in concept_lower:
                return visual
        
        return f"character embodying {concept}"
    
    def _trouble_to_visual(self, trouble: str) -> str:
        """Convert FATE trouble to visual hints"""
        trouble_lower = trouble.lower()
        
        if 'dark' in trouble_lower or 'shadow' in trouble_lower:
            return "shadowy elements, mysterious aura"
        elif 'enemy' in trouble_lower or 'rival' in trouble_lower:
            return "tense expression, watchful stance"
        elif 'curse' in trouble_lower or 'cursed' in trouble_lower:
            return "mystical markings, supernatural glow"
        elif 'debt' in trouble_lower or 'owe' in trouble_lower:
            return "worried expression, burden visible"
        else:
            return "determined but troubled expression"
    
    def _aspect_to_visual(self, aspect: str) -> str:
        """Convert FATE aspect to visual element"""
        aspect_lower = aspect.lower()
        
        visual_mappings = {
            'fire': 'flames and ember effects',
            'ice': 'frost and crystalline elements',
            'shadow': 'dark shadows and mysterious lighting',
            'light': 'bright illumination and holy glow',
            'storm': 'lightning and turbulent weather',
            'ancient': 'old ruins and weathered stone',
            'magical': 'mystical energy and arcane symbols',
            'noble': 'elegant architecture and fine details',
            'dangerous': 'ominous atmosphere and warning signs',
            'peaceful': 'serene lighting and calm colors'
        }
        
        for key, visual in visual_mappings.items():
            if key in aspect_lower:
                return visual
        
        return f"visual representation of {aspect}"
    
    def _generate_image_with_gradio(self, prompt: str, filename: str, session_id: str, image_type: str) -> Optional[str]:
        """Generate image using Gradio client"""
        try:
            print(f"🎨 Generating {image_type} image...")
            print(f"📝 Prompt: {prompt[:100]}...")
            
            client = Client("taufiqdp/FLUX")
            
            result = client.predict(
                prompt=prompt,
                seed=random.randint(0, 2**32 - 1),
                randomize_seed=False,
                width=1024,
                height=1024,
                guidance_scale=4.5,
                num_inference_steps=30,
                api_name="/infer"
            )
            
            source_path = result[0]
            if not source_path or not os.path.exists(source_path):
                raise ValueError("Gradio client did not return a valid file path")
            
            # Create session directory
            session_dir = os.path.join(self.output_dir, session_id)
            if not os.path.exists(session_dir):
                os.makedirs(session_dir)
            
            # Copy to final location
            final_path = os.path.join(session_dir, f"{filename}.png")
            shutil.copy(source_path, final_path)
            
            print(f"✅ Image generated: {final_path}")
            return final_path
            
        except Exception as e:
            print(f"❌ Error generating image: {e}")
            return None
    
    def _safe_filename(self, name: str) -> str:
        """Convert name to safe filename"""
        return re.sub(r'[^\w\-]+', '_', name.lower())


# Convenience functions for easy integration
def generate_character_image(character_data: Dict[str, Any], session_id: str = "default") -> Optional[str]:
    """Generate character portrait"""
    generator = FATEImageGenerator()
    return generator.generate_character_portrait(character_data, session_id)


def generate_scene_image(scene_data: Dict[str, Any], session_id: str = "default") -> Optional[str]:
    """Generate scene image"""
    generator = FATEImageGenerator()
    return generator.generate_scene_image(scene_data, session_id)


def generate_situation_image(situation_data: Dict[str, Any], session_id: str = "default") -> Optional[str]:
    """Generate situation image"""
    generator = FATEImageGenerator()
    return generator.generate_situation_image(situation_data, session_id)


def generate_aspect_image(aspect_name: str, context: str = "", session_id: str = "default") -> Optional[str]:
    """Generate aspect visualization"""
    generator = FATEImageGenerator()
    return generator.generate_aspect_visualization(aspect_name, context, session_id)