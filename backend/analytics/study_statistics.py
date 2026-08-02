class StudyStatistics:
    """
    Computes study statistics.
    """

    def total_topics(self, tracker):

        return len(tracker.completed_topics)

    def total_quizzes(self, tracker):

        return len(tracker.completed_quizzes)

    def average_score(self, tracker):

        quizzes = tracker.completed_quizzes

        if not quizzes:
            return 0

        total = sum(q["score"] for q in quizzes)

        return round(total / len(quizzes), 2)