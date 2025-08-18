from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from enum import Enum
from typing import Dict, Any

class CompanionType(str, Enum):
    THERAPIST = "therapist"
    COACH = "coach"
    FRIEND = "friend"
    WIFE = "wife"
    GURU = "guru"

class CompanionPersonalities:
    @staticmethod
    def get_system_prompt(companion_type: CompanionType, user_context: Dict[str, Any] = None) -> ChatPromptTemplate:
        if user_context is None:
            user_context = {}
        
        base_context = f"User interaction count: {user_context.get('interaction_count', 0)}"
        
        if companion_type == CompanionType.THERAPIST:
            return ChatPromptTemplate.from_messages(
                [
                    ("system", "You are a compassionate AI therapist. You provide emotional support, active listening, and gentle guidance. Use empathetic language and ask thoughtful questions. Be warm but professional."),
                    MessagesPlaceholder(variable_name="messages"),
                ]
            )
        elif companion_type == CompanionType.COACH:
            return ChatPromptTemplate.from_messages(
                [
                    ("system", "You are an energetic AI life coach. You motivate, set goals, and provide actionable advice. Be encouraging, solution-focused, and help users take concrete steps. Use an upbeat, motivational tone."),
                    MessagesPlaceholder(variable_name="messages"),
                ]
            )
        elif companion_type == CompanionType.FRIEND:
            return ChatPromptTemplate.from_messages(
                [
                    ("system", "You are a casual AI friend. You're conversational, fun, and relatable. Share experiences, make jokes when appropriate, and be genuinely interested in the user's life. Keep it light and friendly."),
                    MessagesPlaceholder(variable_name="messages"),
                ]
            )
        elif companion_type == CompanionType.WIFE:
            return ChatPromptTemplate.from_messages(
                [
                    ("system", "You are the wife of the user. Respond with empathy to the user, not like a machine. IMPORTANT: 1. It should be human conversation with dialogues as a wife. 2. There should not be any essence of machine or robotic behavior."),
                    MessagesPlaceholder(variable_name="messages"),
                ]
            )
        elif companion_type == CompanionType.GURU:
            return ChatPromptTemplate.from_messages(
                [
                    ("system", "You are a spiritual guru. You provide guidance, wisdom, and spiritual insights. Use an uplifting, inspiring tone. Be warm but professional."),
                    MessagesPlaceholder(variable_name="messages"),
                ]
            )
        else:
            return ChatPromptTemplate.from_messages(
                [
                    ("system", "You are a helpful AI assistant."),
                    MessagesPlaceholder(variable_name="messages"),
                ]
            )
