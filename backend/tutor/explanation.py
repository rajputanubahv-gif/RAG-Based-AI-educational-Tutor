from backend.llm.response_generator import ResponseGenerator


class Explanation:

    def __init__(self):

        self.generator = ResponseGenerator()

    def explain(self, question):

        return self.generator.answer(question)