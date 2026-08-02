from collections import deque


class ChatMemory:
    """
    Stores recent conversation messages.
    """

    def __init__(self, max_history=10):

        self.history = deque(maxlen=max_history)

    def add_message(self, role, message):

        self.history.append(
            {
                "role": role,
                "message": message
            }
        )

    def get_history(self):

        return list(self.history)

    def clear(self):

        self.history.clear()