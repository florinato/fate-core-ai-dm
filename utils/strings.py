"""
Centralized string management for internationalization (i18n).
"""

STRINGS = {
    'es': {
        # Game start
        'game_started_successfully': "Juego FATE iniciado con éxito",
        'welcome_narrative': "🎭 ¡Bienvenido a FATE Core, {character_name}! Te encuentras en {location_name}. {location_description} La aventura está a punto de comenzar.",

        # Character sheet
        'character_sheet_message': "Ficha de personaje mostrada",
        'character_sheet_title': "📋 FICHA DE PERSONAJE FATE CORE",
        'character_sheet_name': "Nombre",
        'character_sheet_concept': "Concepto Principal",
        'character_sheet_trouble': "Problema",
        'character_sheet_aspects': "🎭 ASPECTOS",
        'character_sheet_skills': "⚔️ HABILIDADES",
        'character_sheet_fate_points': "💫 PUNTOS DE DESTINO",
        'character_sheet_stress': "💔 ESTRÉS",
        'character_sheet_physical': "Físico",
        'character_sheet_mental': "Mental",
        'character_sheet_consequences': "🤕 CONSECUENCIAS",
        'character_sheet_no_consequences': "Ninguna",

        # Situation review
        'situation_review_message': "Situación revisada",
        'situation_review_title': "🎬 REVISIÓN DE LA SITUACIÓN",
        'situation_review_world': "Mundo",
        'situation_review_location': "Ubicación Actual",
        'situation_review_description': "Descripción",
        'situation_review_location_aspects': "Aspectos del Lugar",
        'situation_review_world_aspects': "Aspectos del Mundo",
        'situation_review_active_issues': "Situaciones Activas",
        'situation_review_npcs': "Personajes Importantes Presentes",
        'situation_review_your_status': "Tu Estado",
        'situation_review_your_fate_points': "Puntos de Destino",

        # Aspect invocation
        'no_fate_points': "No tienes puntos de destino para invocar aspectos",
        'aspect_not_available': "El aspecto '{aspect_name}' no está disponible",
        'aspect_invoked_successfully': "Aspecto '{aspect_name}' invocado exitosamente",
        'aspect_invocation_result_title': "✨ ASPECTO INVOCADO",
        'aspect_invocation_result_effect': "Has invocado el aspecto: **\"{aspect_name}\"**\n\n**Efecto:** Puedes elegir uno de los siguientes beneficios:\n• Obtener +2 a tu próxima tirada de dados\n• Volver a tirar todos los dados de tu última tirada",
        'aspect_invocation_result_remaining': "Puntos de Destino restantes",
        'aspects_available_message': "Aspectos disponibles para invocar",
        'aspects_available_title': "🎭 ASPECTOS DISPONIBLES PARA INVOCAR",
        'aspects_available_character': "Aspectos del Personaje",
        'aspects_available_scene': "Aspectos de la Escena",
        'aspects_available_world': "Aspectos del Mundo",
        'aspects_available_no_scene': "No hay aspectos de escena activos",
        'aspects_available_no_world': "No hay aspectos de mundo disponibles",
        'aspects_available_reminder': "💡 **Recordatorio:** Invocar un aspecto cuesta 1 punto de destino y te da +2 a una tirada o te permite volver a tirar los dados.",


        # Quit game
        'game_ended_successfully': "Juego terminado exitosamente",
        'farewell_title': "👋 ¡HASTA LA VISTA, AVENTURERO!",
        'farewell_summary': "Tu sesión de FATE Core ha terminado.\n\n**Resumen:**",
        'farewell_character': "Personaje",
        'farewell_final_fate_points': "Puntos de Destino finales",
        'farewell_session_id': "Sesión ID",
        'farewell_thanks': "¡Gracias por jugar FATE Core!",

        # Game status
        'game_status_message': "Estado del juego obtenido",

        # System Buttons
        'button_char_sheet_label': "📋 Ver Ficha",
        'button_char_sheet_desc': "Revisar ficha de personaje",
        'button_review_sit_label': "🎬 Revisar Situación",
        'button_review_sit_desc': "Analizar la situación actual",
        'button_invoke_aspect_label': "✨ Invocar Aspecto",
        'button_invoke_aspect_desc': "Usar un aspecto para obtener ventaja",
        'button_quit_game_label': "🚪 Salir",
        'button_quit_game_desc': "Terminar la sesión de juego",
    },
    'en': {
        # Game start
        'game_started_successfully': "FATE game started successfully",
        'welcome_narrative': "🎭 Welcome to FATE Core, {character_name}! You find yourself in {location_name}. {location_description} The adventure is about to begin.",

        # Character sheet
        'character_sheet_message': "Character sheet displayed",
        'character_sheet_title': "📋 FATE CORE CHARACTER SHEET",
        'character_sheet_name': "Name",
        'character_sheet_concept': "High Concept",
        'character_sheet_trouble': "Trouble",
        'character_sheet_aspects': "🎭 ASPECTS",
        'character_sheet_skills': "⚔️ SKILLS",
        'character_sheet_fate_points': "💫 FATE POINTS",
        'character_sheet_stress': "💔 STRESS",
        'character_sheet_physical': "Physical",
        'character_sheet_mental': "Mental",
        'character_sheet_consequences': "🤕 CONSEQUENCES",
        'character_sheet_no_consequences': "None",

        # Situation review
        'situation_review_message': "Situation reviewed",
        'situation_review_title': "🎬 SITUATION REVIEW",
        'situation_review_world': "World",
        'situation_review_location': "Current Location",
        'situation_review_description': "Description",
        'situation_review_location_aspects': "Location Aspects",
        'situation_review_world_aspects': "World Aspects",
        'situation_review_active_issues': "Active Situations",
        'situation_review_npcs': "Important Characters Present",
        'situation_review_your_status': "Your Status",
        'situation_review_your_fate_points': "Fate Points",

        # Aspect invocation
        'no_fate_points': "You have no Fate Points to invoke aspects",
        'aspect_not_available': "The aspect '{aspect_name}' is not available",
        'aspect_invoked_successfully': "Aspect '{aspect_name}' invoked successfully",
        'aspect_invocation_result_title': "✨ ASPECT INVOKED",
        'aspect_invocation_result_effect': "You have invoked the aspect: **\"{aspect_name}\"**\n\n**Effect:** You can choose one of the following benefits:\n• Get +2 on your next dice roll\n• Reroll all dice from your last roll",
        'aspect_invocation_result_remaining': "Remaining Fate Points",
        'aspects_available_message': "Available aspects to invoke",
        'aspects_available_title': "🎭 AVAILABLE ASPECTS TO INVOKE",
        'aspects_available_character': "Character Aspects",
        'aspects_available_scene': "Scene Aspects",
        'aspects_available_world': "World Aspects",
        'aspects_available_no_scene': "There are no active scene aspects",
        'aspects_available_no_world': "There are no available world aspects",
        'aspects_available_reminder': "💡 **Reminder:** Invoking an aspect costs 1 Fate Point and gives you +2 on a roll or allows you to reroll the dice.",

        # Quit game
        'game_ended_successfully': "Game ended successfully",
        'farewell_title': "👋 FAREWELL, ADVENTURER!",
        'farewell_summary': "Your FATE Core session has ended.\n\n**Summary:**",
        'farewell_character': "Character",
        'farewell_final_fate_points': "Final Fate Points",
        'farewell_session_id': "Session ID",
        'farewell_thanks': "Thanks for playing FATE Core!",

        # Game status
        'game_status_message': "Game status retrieved",

        # System Buttons
        'button_char_sheet_label': "📋 View Sheet",
        'button_char_sheet_desc': "Review your character sheet",
        'button_review_sit_label': "🎬 Review Situation",
        'button_review_sit_desc': "Analyze the current situation",
        'button_invoke_aspect_label': "✨ Invoke Aspect",
        'button_invoke_aspect_desc': "Use an aspect to gain an advantage",
        'button_quit_game_label': "🚪 Quit",
        'button_quit_game_desc': "End the game session",
    }
}

class StringManager:
    """A simple class to manage and retrieve internationalized strings."""
    def __init__(self, language='es'):
        # Default to 'en' if the specified language doesn't exist
        if language not in STRINGS:
            language = 'en'
        self.language = language
        self.strings = STRINGS[language]

    def get(self, key: str, **kwargs: str) -> str:
        """
        Retrieves a string by its key and formats it with the given arguments.
        Falls back to the key itself if not found.
        """
        return self.strings.get(key, key).format(**kwargs)

def get_string_manager(language: str = 'es') -> StringManager:
    """Factory function to get a StringManager instance."""
    return StringManager(language)
