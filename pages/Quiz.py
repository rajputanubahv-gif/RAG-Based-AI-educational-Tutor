import streamlit as st

from backend.tutor.quiz_generator import QuizGenerator
from database.database import Database

quiz_generator = QuizGenerator()

database = Database()


st.set_page_config(
    page_title="Quiz",
    page_icon="📝",
    layout="wide"
)
st.title("📝 AI Quiz Generator")

st.write(
    "Generate quizzes from your knowledge base."
)
subjects = [
    "Biology",
    "Chemistry",
    "Physics",
    "Mathematics",
    "Computer Science",
    "History",
    "Geography",
    "Psychology",
    "Philosophy",
    "Economics"
]
selected_subject = st.selectbox(
    "Select Subject",
    subjects
)
topic = st.text_input(
    "Topic (Optional)"
)
num_questions = st.slider(
    "Number of Questions",
    min_value=5,
    max_value=20,
    value=10
)

if st.button("Generate Quiz"):
    with st.spinner("Generating Quiz..."):
        quiz = quiz_generator.generate_quiz(
            subject=selected_subject,
            topic=topic,
            num_questions=num_questions
        )
        st.session_state.quiz = quiz
        st.session_state.quiz_answers = {}
        st.session_state.quiz_index = 0
        st.session_state.quiz_generated = True

if st.session_state.get("quiz_generated"):
    st.subheader("Quiz")
    quiz_obj = st.session_state.get("quiz")
    questions = []

    if isinstance(quiz_obj, dict) and "questions" in quiz_obj:
        questions = quiz_obj["questions"]
    elif isinstance(quiz_obj, dict) and "raw" in quiz_obj:
        st.markdown("### Raw quiz output")
        st.write(quiz_obj["raw"])

    if questions:
        current_index = st.session_state.get("quiz_index", 0)
        current_question = questions[current_index]
        qid = current_question.get("id", current_index + 1)
        qtext = current_question.get("question", "")
        options = current_question.get("options", {})

        st.markdown(f"#### Question {current_index + 1} of {len(questions)}")
        st.write(qtext)

        cols = st.columns(2)
        selected_answer = None
        option_keys = ["A", "B", "C", "D"]

        for option_label in option_keys:
            if option_label not in options:
                continue
            option_text = options[option_label]
            with cols[0 if option_keys.index(option_label) < 2 else 1]:
                if st.button(f"{option_label}. {option_text}", key=f"opt_{qid}_{option_label}"):
                    selected_answer = option_label

        if selected_answer:
            st.session_state.quiz_answers[str(qid)] = selected_answer
            st.success(f"Selected: {selected_answer}")

        nav_cols = st.columns([1, 1, 1])
        with nav_cols[0]:
            if st.button("Previous", disabled=current_index == 0):
                st.session_state.quiz_index = max(0, current_index - 1)
                st.rerun()
        with nav_cols[1]:
            if st.button("Next", disabled=current_index >= len(questions) - 1):
                st.session_state.quiz_index = min(len(questions) - 1, current_index + 1)
                st.rerun()
        with nav_cols[2]:
            if st.button("Regenerate Question"):
                regenerated = quiz_generator.regenerate_question(
                    subject=selected_subject,
                    topic=topic,
                    question_number=qid
                )
                if isinstance(regenerated, dict) and "question" in regenerated:
                    questions[current_index] = regenerated
                    st.session_state.quiz["questions"] = questions
                    st.rerun()
                else:
                    st.warning("Could not regenerate the question cleanly. Please try again.")

        if st.button("Submit Quiz"):
            total = len(questions)
            score = 0
            feedback = []
            for q in questions:
                qid = q.get("id")
                correct = q.get("answer")
                user_ans = st.session_state.quiz_answers.get(str(qid))
                is_correct = (user_ans == correct)
                if is_correct:
                    score += 1
                feedback.append({
                    "id": qid,
                    "question": q.get("question"),
                    "correct": correct,
                    "your_answer": user_ans,
                    "is_correct": is_correct,
                    "explanation": q.get("explanation", "")
                })

            st.success(f"You scored {score} / {total}")
            for f in feedback:
                st.markdown(f"**Q{f['id']}:** {f['question']}")
                st.write(f"Correct: {f['correct']}, Your answer: {f['your_answer']}")
                if f["explanation"]:
                    st.write(f"Explanation: {f['explanation']}")

            database.save_quiz(
                username=st.session_state.get("username", "Guest"),
                topic=topic if topic else selected_subject,
                score=score,
                total=total
            )

            st.success("Quiz Result Saved Successfully.")
