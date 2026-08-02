from backend.memory.conversation_manager import ConversationManager

memory = ConversationManager()

memory.add_user_message(
    "Explain AI."
)

memory.add_ai_message(
    "Artificial Intelligence is..."
)

memory.add_user_message(
    "Give an example."
)

print(
    memory.get_conversation()
)