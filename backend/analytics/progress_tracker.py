from datetime import datetime


class ProgressTracker:
    """
    Tracks completed topics and quizzes.
    """

    def __init__(self):

        self.completed_topics = []
        self.completed_quizzes = []

    def complete_topic(self, topic):

        self.completed_topics.append({
            "topic": topic,
            "completed_at": datetime.now()
        })

    def complete_quiz(self, topic, score):

        self.completed_quizzes.append({
            "topic": topic,
            "score": score,
            "completed_at": datetime.now()
        })

    def get_completed_topics(self):

        return self.completed_topics

    def get_completed_quizzes(self):

        return self.completed_quizzes