from backend.llm.response_generator import ResponseGenerator
from backend.tutor.quiz_generator import QuizGenerator
from backend.tutor.flashcards import FlashcardGenerator
from backend.tutor.answer_evaluator import AnswerEvaluator


class TutorEngine:

    def __init__(self):

        self.generator = ResponseGenerator()
        self.quiz = QuizGenerator()
        self.flashcards = FlashcardGenerator()
        self.evaluator = AnswerEvaluator()

    def explain(self, question):

        return self.generator.answer(question)

    def generate_quiz(self, topic):

        return self.quiz.generate(topic)

    def generate_flashcards(self, topic):

        return self.flashcards.generate(topic)

    def evaluate_answer(
        self,
        question,
        student_answer
    ):

        return self.evaluator.evaluate(
            question,
            student_answer
        )