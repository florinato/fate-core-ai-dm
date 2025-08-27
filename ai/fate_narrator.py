#!/usr/bin/env python3
"""
FATE Narrator - AI storytelling specifically designed for FATE Core system.

Focuses on:
- Aspect-driven narrative
- Issue-based storytelling
- Collaborative world building
- Scene-based structure
"""

import json
from typing import Any, Dict, List, Tuple, Union

from ai.ai_provider_interface import AIProviderInterface

# Import FATE RAG system
try:
    from core.rag_manager import query_fate_rules
    RAG_AVAILABLE = True
    print("✅ RAG system loaded successfully")
except ImportError:
    RAG_AVAILABLE = False
    print("[WARNING] RAG system not available - FATE rules context disabled")

# Import conversation logger
try:
    from utils.conversation_logger import ConversationLogger
    LOGGER_AVAILABLE = True
except ImportError:
    LOGGER_AVAILABLE = False
    print("[WARNING] Conversation logger not available")


class FATENarrator:
    """FATE-specific narrator that understands Issues, Faces, and Places."""

    def __init__(self, engine_or_provider: Union[AIProviderInterface, Any]):
        # Handle both FATEEngine and AIProviderInterface for backward compatibility
        if hasattr(engine_or_provider, 'motor_fate'):
            # It's a FATEEngine
            self.engine = engine_or_provider
            # Try to get AI provider from engine, or initialize one
            if hasattr(engine_or_provider, 'ai_provider') and engine_or_provider.ai_provider:
                self.provider: AIProviderInterface = engine_or_provider.ai_provider
            else:
                # Initialize AI provider
                from ai.gemini_provider import GeminiProvider
                self.provider: AIProviderInterface = GeminiProvider()
        else:
            # It's an AIProviderInterface
            self.provider: AIProviderInterface = engine_or_provider
            self.engine = None
        
        # Initialize conversation logger if available
        if LOGGER_AVAILABLE:
            self.logger = ConversationLogger()
        else:
            self.logger = None

    def _get_fate_context(self, situation: str) -> str:
        """Get FATE-specific context for the situation."""
        if not RAG_AVAILABLE:
            return ""

        try:
            # Query FATE rules for relevant context
            results = query_fate_rules(situation, n_results=2)
            if results:
                context_parts = []
                for result in results:
                    content = result.get("content", "")
                    if content:
                        context_parts.append(content[:300] + "..." if len(content) > 300 else content)

                if context_parts:
                    context = "\n\n**CONTEXTO DE REGLAS FATE:**\n" + "\n\n".join(context_parts)
                    return f"\n{context}\n"
            return ""
        except Exception as e:
            print(f"[WARNING] Error getting FATE context: {e}")
            return ""

    def _log_interaction(self, interaction_type: str, content: str, data: Dict[str, Any] = None):
        """Log interaction if logger is available."""
        if self.logger:
            if interaction_type == "player_input":
                self.logger.log_player_input(content, data)
            elif interaction_type == "narrator_response":
                self.logger.log_narrator_response(content, data)
            elif interaction_type == "system_action":
                self.logger.log_system_action(content, data)

    def narrate_scene(self, game_situation: Dict[str, Any], language: str = "Spanish") -> Tuple[str, List[str]]:
        """
        Narrate a FATE scene based on current game situation.
        Returns (narration, options).
        """
        # Extract situation elements
        current_place = game_situation.get("current_place", {})
        active_issues = game_situation.get("active_issues", [])
        player_aspects = game_situation.get("player_aspects", [])
        world_aspects = game_situation.get("world_aspects", [])
        scene_aspects = game_situation.get("scene_aspects", [])
        fate_points = game_situation.get("fate_points", 3)
        session_log = game_situation.get("session_log", [])

        # Get FATE context
        situation_desc = f"scene at {current_place.get('name', 'unknown place')} with issues {[i.get('name') for i in active_issues]}"
        fate_context = self._get_fate_context(situation_desc)

        # Build context for AI
        context_parts = [
            f"Eres un Director de Juego de FATE Core. Tu idioma de respuesta debe ser siempre {language}, sin importar el idioma de entrada.",
            fate_context,
            "**SITUACIÓN ACTUAL:**",
            f"- Ubicación: {current_place.get('name', 'Desconocida')} - {current_place.get('description', '')}",
            f"- Aspectos del Lugar: {', '.join(current_place.get('aspects', []))}",
            f"- Aspectos del Mundo: {', '.join(world_aspects)}",
            f"- Aspectos de Escena: {', '.join(scene_aspects)}",
            f"- Puntos de Destino del Jugador: {fate_points}",
        ]

        if active_issues:
            context_parts.append("**PROBLEMAS ACTIVOS:**")
            for issue in active_issues:
                context_parts.append(f"- {issue.get('name')}: {issue.get('description')}")

        if player_aspects:
            context_parts.append(f"**ASPECTOS DEL JUGADOR:** {', '.join(player_aspects)}")

        if session_log:
            context_parts.append("**EVENTOS RECIENTES:**")
            for event in session_log[-3:]:  # Last 3 events
                context_parts.append(f"- {event}")

        # Create the prompt
        prompt = "\n".join(context_parts) + f"""

**TAREA:** Crea una escena FATE que:
1. Establezca una situación interesante sin resolverla
2. Presente al jugador un punto de decisión claro
3. Se conecte con problemas y aspectos activos
4. Dé agencia al jugador - ¡no decidas por él!

**REGLAS CRÍTICAS:**
- NUNCA escribas "Decides..." o "Eliges..."
- NUNCA describas al jugador tomando acciones
- SOLO describe la situación y el entorno
- TERMINA con una pregunta o punto de decisión claro
- Deja que el JUGADOR decida qué hace su personaje

**INCORRECTO:** "Decides investigar el artefacto y extiendes la mano para tocarlo."
**CORRECTO:** "Una esfera de obsidiana pulsa con luz tenue sobre el pedestal. ¿Qué haces?"

**FORMATO DE RESPUESTA:** Solo JSON con claves 'narration' y 'options'.

{{
    "narration": "Descripción de la escena en {language} que presenta una situación y pregunta qué quiere hacer el jugador...",
    "options": [
        "Acción específica que el jugador podría tomar",
        "Enfoque alternativo a la situación",
        "Forma diferente de interactuar con la escena",
        "Solución creativa o opción de investigación"
    ]
}}"""

        try:
            response = self.provider.generate_json(prompt)

            if isinstance(response, str):
                response_data = json.loads(response)
            else:
                response_data = response

            narration = response_data.get("narration", "Te encuentras en una situación interesante.")
            options = response_data.get("options", [
                "Mirar alrededor cuidadosamente",
                "Hablar con alguien cercano",
                "Investigar la situación",
                "Tomar acción directa"
            ])

            # Log the interaction
            self._log_interaction("system_action", "Scene narration generated", {
                "narration": narration,
                "options": options,
                "situation": situation_desc
            })

            return narration, options

        except Exception as e:
            print(f"[ERROR] FATE narrator failed: {e}")
            # Fallback narration
            place_name = current_place.get("name", "este lugar")
            fallback_narration = f"Te encuentras en {place_name}. "
            if active_issues:
                issue_name = active_issues[0].get("name", "una situación")
                fallback_narration += f"El asunto de '{issue_name}' pesa en tu mente. ¿Qué haces?"

            fallback_options = [
                "Examinar los alrededores",
                "Considerar tu próximo movimiento",
                "Buscar a alguien con quien hablar",
                "Tomar acción"
            ]

            # Log the fallback
            self._log_interaction("system_action", "Scene narration fallback", {
                "narration": fallback_narration,
                "options": fallback_options,
                "error": str(e)
            })

            return fallback_narration, fallback_options

    def resolve_action(self, action_description: str, game_situation: Dict[str, Any],
                      language: str = "Spanish") -> Tuple[str, Dict[str, Any]]:
        """
        Resolve a player action in FATE terms.
        Returns (outcome_narration, game_updates).
        """
        # Log player action
        self._log_interaction("player_input", action_description, {"context": "action_resolution"})

        # Extract situation
        current_place = game_situation.get("current_place", {})
        active_issues = game_situation.get("active_issues", [])
        player_aspects = game_situation.get("player_aspects", [])
        fate_points = game_situation.get("fate_points", 3)

        # Get FATE context for action resolution
        fate_context = self._get_fate_context(f"resolving action {action_description}")

        # Build prompt for action resolution
        prompt = f"""Eres un Director de Juego de FATE Core resolviendo una acción del jugador. Tu idioma de respuesta debe ser siempre {language}.
{fate_context}

**SITUACIÓN ACTUAL:**
- Ubicación: {current_place.get('name', 'Desconocida')} - {current_place.get('description', '')}
- Aspectos del Lugar: {', '.join(current_place.get('aspects', []))}
- Aspectos del Jugador: {', '.join(player_aspects)}
- Puntos de Destino del Jugador: {fate_points}

**PROBLEMAS ACTIVOS:**
{chr(10).join([f"- {issue.get('name')}: {issue.get('description')}" for issue in active_issues])}

**ACCIÓN DEL JUGADOR:** {action_description}

**TAREA:** Resuelve esta acción específica que el jugador eligió usando principios de FATE Core:
1. Determina si esto es Superar, Crear Ventaja, Atacar o Defender
2. Considera si los aspectos deberían ser invocados o forzados
3. Determina el resultado y cualquier consecuencia
4. Avanza la historia de manera significativa

**REGLAS CRÍTICAS:**
- El jugador YA decidió hacer esta acción
- Describe los RESULTADOS de su acción elegida
- NO agregues acciones adicionales que el jugador no eligió
- Enfócate en consecuencias y resultados, no en nuevas decisiones

**FORMATO DE RESPUESTA:** Solo JSON con claves 'outcome' y 'updates'.

{{
    "outcome": "Narración de lo que sucede como resultado de la acción del jugador en {language}...",
    "updates": {{
        "scene_aspects_added": ["Nuevo Aspecto de Escena"],
        "scene_aspects_removed": ["Aspecto Eliminado"],
        "issue_progress": "Cómo esto afecta los problemas activos",
        "fate_points_change": 0,
        "new_complications": ["Cualquier nuevo problema creado"]
    }}
}}"""

        try:
            response = self.provider.generate_json(prompt)

            if isinstance(response, str):
                response_data = json.loads(response)
            else:
                response_data = response

            outcome = response_data.get("outcome", f"Intentas: {action_description}")
            updates = response_data.get("updates", {})

            # Log the resolution
            self._log_interaction("narrator_response", outcome, {
                "action": action_description,
                "updates": updates
            })

            return outcome, updates

        except Exception as e:
            print(f"[ERROR] FATE action resolution failed: {e}")
            # Fallback resolution
            fallback_outcome = f"Intentas {action_description.lower()}. El resultado es incierto, pero sientes que las cosas están cambiando."
            fallback_updates = {"issue_progress": "La situación se desarrolla más."}

            # Log the fallback
            self._log_interaction("narrator_response", fallback_outcome, {
                "action": action_description,
                "updates": fallback_updates,
                "error": str(e)
            })

            return fallback_outcome, fallback_updates

    def present_choice(self, situation_description: str, game_situation: Dict[str, Any],
                      language: str = "Spanish") -> Tuple[str, List[str]]:
        """
        Present a choice to the player without resolving it automatically.
        This gives the player agency instead of the GM deciding for them.
        """
        current_place = game_situation.get("current_place", {})
        active_issues = game_situation.get("active_issues", [])
        player_aspects = game_situation.get("player_aspects", [])

        fate_context = self._get_fate_context(f"presenting choice for {situation_description}")

        prompt = f"""Eres un Director de Juego de FATE Core presentando una elección. Responde en {language}.
{fate_context}

**SITUACIÓN ACTUAL:**
- Ubicación: {current_place.get('name', 'Desconocida')}
- Aspectos del Jugador: {', '.join(player_aspects)}
- Problemas Activos: {', '.join([i.get('name', '') for i in active_issues])}

**SITUACIÓN:** {situation_description}

**TAREA:** Presenta esta situación al jugador y dale opciones significativas:
1. No resuelvas nada automáticamente
2. Presenta la situación claramente
3. Ofrece 3-4 opciones distintas que podrían llevar a diferentes resultados
4. Cada opción debería potencialmente invocar diferentes aspectos o enfoques

**REGLAS CRÍTICAS:**
- NUNCA escribas lo que el jugador hace o decide
- SOLO describe la situación y el entorno
- TERMINA con "¿Qué haces?" o pregunta similar
- Presenta OPCIONES, no elijas por el jugador

**FORMATO DE RESPUESTA:** Solo JSON con claves 'narration' y 'options'.

{{
    "narration": "Descripción clara de la situación en {language}, terminando con '¿Qué haces?'",
    "options": [
        "Opción 1: Enfoque directo",
        "Opción 2: Enfoque astuto/sigiloso",
        "Opción 3: Enfoque social/diplomático",
        "Opción 4: Solución creativa basada en aspectos"
    ]
}}"""

        try:
            response = self.provider.generate_json(prompt)

            if isinstance(response, str):
                response_data = json.loads(response)
            else:
                response_data = response

            narration = response_data.get("narration", f"{situation_description} ¿Qué haces?")
            options = response_data.get("options", [
                "Tomar acción directa",
                "Buscar otro enfoque",
                "Tratar de hablar para salir del problema",
                "Usar tus aspectos creativamente"
            ])

            return narration, options

        except Exception as e:
            print(f"[ERROR] Choice presentation failed: {e}")
            return f"{situation_description} ¿Qué haces?", [
                "Tomar acción directa",
                "Buscar otro enfoque",
                "Tratar de hablar para salir del problema",
                "Usar tus aspectos creativamente"
            ]

    def generate_npc_dialogue(self, npc_data: Dict[str, Any], player_input: str,
                             game_situation: Dict[str, Any], language: str = "Spanish") -> str:
        """Generate FATE-appropriate NPC dialogue."""
        # Get FATE context for social interaction
        fate_context = self._get_fate_context(f"NPC dialogue social interaction {npc_data.get('name')}")

        # Extract NPC information
        npc_name = npc_data.get("name", "Desconocido")
        npc_aspects = npc_data.get("aspects", [])
        npc_motivation = npc_data.get("motivation", "Motivación desconocida")
        related_issue = npc_data.get("related_issue", "")
        dialogue_style = npc_data.get("dialogue_style", "")

        # Build prompt
        prompt = f"""Estás interpretando un PNJ en un juego de FATE Core. Responde en {language}.
{fate_context}

**INFORMACIÓN DEL PNJ:**
- Nombre: {npc_name}
- Aspectos: {', '.join(npc_aspects)}
- Motivación: {npc_motivation}
- Problema Relacionado: {related_issue}
- Estilo de Diálogo: {dialogue_style}

**SITUACIÓN ACTUAL:**
- Ubicación: {game_situation.get('current_place', {}).get('name', 'Desconocida')}
- Problemas Activos: {', '.join([i.get('name', '') for i in game_situation.get('active_issues', [])])}

**EL JUGADOR DICE:** "{player_input}"

**TAREA:** Responde como {npc_name} en personaje. Considera:
1. Cómo tus aspectos y motivación influyen en tu respuesta
2. Tu relación con los problemas activos
3. Oportunidades para invocación o forzado de aspectos
4. El enfoque colaborativo de narración de FATE

**RESPUESTA:** Solo el diálogo del PNJ, nada más."""

        try:
            response = self.provider.generate_text(prompt, max_tokens=200, temperature=0.8)

            # Clean up response
            response = response.strip()
            if response.startswith(f"{npc_name}:"):
                response = response[len(npc_name):].lstrip(": ").strip()

            # Remove quotes if AI added them
            if response.startswith('"') and response.endswith('"'):
                response = response[1:-1]

            return response

        except Exception as e:
            print(f"[ERROR] NPC dialogue generation failed: {e}")
            return f"*{npc_name} parece pensativo sobre lo que has dicho.*"

    def suggest_compel(self, aspect: str, game_situation: Dict[str, Any], language: str = "Spanish") -> str:
        """Suggest a compel for a player aspect."""
        fate_context = self._get_fate_context(f"compelling aspect {aspect}")

        current_place = game_situation.get("current_place", {})
        active_issues = game_situation.get("active_issues", [])

        prompt = f"""Eres un DJ de FATE Core sugiriendo un forzado. Responde en {language}.
{fate_context}

**ASPECTO A FORZAR:** {aspect}

**SITUACIÓN ACTUAL:**
- Ubicación: {current_place.get('name', 'Desconocida')}
- Problemas Activos: {', '.join([i.get('name', '') for i in active_issues])}

**TAREA:** Sugiere un forzado para este aspecto que:
1. Cree complicaciones interesantes
2. Se conecte con la situación actual o problemas
3. Ofrezca desarrollo significativo de la historia
4. Valga un Punto de Destino

**RESPUESTA:** Solo la sugerencia de forzado, comenzando con "Porque tienes '{aspect}'..."
"""

        try:
            response = self.provider.generate_text(prompt, max_tokens=150, temperature=0.7)
            return response.strip()
        except Exception as e:
            print(f"[ERROR] Compel suggestion failed: {e}")
            return f"Porque tienes '{aspect}', te encuentras en una situación complicada."

    def get_conversation_summary(self) -> Dict[str, Any]:
        """Get conversation summary if logger is available."""
        if self.logger:
            return self.logger.get_conversation_summary()
        return {"error": "Logger not available"}

    def save_conversation_log(self) -> str:
        """Save conversation log if logger is available."""
        if self.logger:
            return self.logger.save_readable_log()
        return "Logger not available"