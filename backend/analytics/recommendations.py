class RecommendationEngine:
    """
    Suggests topics based on quiz performance.
    """

    def recommend(self, tracker):

        recommendations = []

        for quiz in tracker.completed_quizzes:

            if quiz["score"] < 6:

                recommendations.append(
                    f"Revise {quiz['topic']}"
                )

        if not recommendations:

            recommendations.append(
                "Keep learning new topics!"
            )

        return recommendations