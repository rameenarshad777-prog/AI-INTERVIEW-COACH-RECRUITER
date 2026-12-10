import streamlit as st
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from streamlit_autorefresh import st_autorefresh
import textwrap
import random
import time
from google import genai


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Interview Coach & Recruiter",
    page_icon="🎯",
    layout="wide"
)
# ==========================================
# WEBSITE ANIMATIONS
# ==========================================

st.markdown("""
<style>

@keyframes fadeIn {
    from {
        opacity: 0;
        transform: translateY(20px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@keyframes gradientMove {
    0% {background-position: 0% 50%;}
    50% {background-position: 100% 50%;}
    100% {background-position: 0% 50%;}
}

.main .block-container {
    animation: fadeIn 0.8s ease-in-out;
}

.stButton > button {
    border-radius: 12px;
    transition: all 0.3s ease;
}

.stButton > button:hover {
    transform: translateY(-3px);
    box-shadow: 0 5px 15px rgba(80, 100, 255, 0.3);
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "page": "Home",
    "profile": {},
    "answers": [],
    "question_index": 0,
    "finished": False,
    "interview_history": [],
    "last_feedback": None,
    "shuffled_questions": [],
    "timer_start": None,
    "timer_question_index": None,
    "interview_id": 0
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# QUESTION BANK
# ===========================================
question_bank = {
    "Software Engineer": [
        "Tell me about yourself.",
        "Why do you want to become a Software Engineer?",
        "Which programming languages do you know?",
        "How do you solve a difficult programming problem?",
        "Why should we hire you?",
        "What is Object-Oriented Programming?",
        "Explain the four pillars of OOP.",
        "What is the difference between a list and a tuple in Python?",
        "What is a database?",
        "What is the difference between SQL and NoSQL?",
        "What is data structure and why is it important?",
        "Explain arrays and linked lists.",
        "What is an algorithm?",
        "What is the difference between stack and queue?",
        "What is debugging?",
        "How do you handle errors in your code?",
        "What is version control?",
        "What is Git and GitHub?",
        "How do you test your software?",
        "Describe a programming project you have completed."
    ],

    "Web Developer": [
        "Tell me about yourself.",
        "Why do you want to become a Web Developer?",
        "What is HTML?",
        "What is CSS?",
        "What is JavaScript used for?",
        "What is the difference between HTML and CSS?",
        "What is responsive web design?",
        "What is the DOM?",
        "What is the difference between frontend and backend?",
        "What is Bootstrap?",
        "What is a CSS selector?",
        "What is the difference between ID and class in CSS?",
        "What is an API?",
        "What is the difference between GET and POST?",
        "What is React?",
        "What is the purpose of a database in web development?",
        "What is website hosting?",
        "How do you make a website mobile-friendly?",
        "How do you debug a website?",
        "Describe a website you have developed."
    ],

    "Data Analyst": [
        "Tell me about yourself.",
        "Why do you want to become a Data Analyst?",
        "What is data analysis?",
        "Which tools are used for data analysis?",
        "How do you handle missing data?",
        "What is Microsoft Excel used for in data analysis?",
        "What is SQL?",
        "What is a database table?",
        "What is data cleaning?",
        "What is data visualization?",
        "What is the difference between mean, median and mode?",
        "What is an outlier?",
        "What is a primary key?",
        "What is a foreign key?",
        "What is the purpose of Power BI?",
        "What is Python used for in data analysis?",
        "What is a pivot table?",
        "What is a dashboard?",
        "How do you identify trends in data?",
        "Describe a data analysis project you have completed."
    ],

    "AI Engineer": [
        "Tell me about yourself.",
        "Why do you want to become an AI Engineer?",
        "What is Artificial Intelligence?",
        "What is Machine Learning?",
        "What is Deep Learning?",
        "What is the difference between AI and Machine Learning?",
        "What is supervised learning?",
        "What is unsupervised learning?",
        "What is a neural network?",
        "What is Natural Language Processing?",
        "What is computer vision?",
        "What is a dataset?",
        "What is model training?",
        "What is overfitting in Machine Learning?",
        "What is Python used for in AI?",
        "What is a chatbot?",
        "What is Generative AI?",
        "What is an AI model?",
        "How can AI be used in healthcare?",
        "Describe an AI project you would like to develop."
    ]
}


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def get_score(answer):
    word_count = len(answer.split())

    if word_count >= 40:
        return 10
    elif word_count >= 20:
        return 7
    elif word_count >= 10:
        return 5
    else:
        return 3


def get_feedback(answer):
    word_count = len(answer.split())

    if word_count >= 40:
        return (
            "Good attempt! Your answer has useful detail. "
            "Try adding a relevant example."
        )

    elif word_count >= 20:
        return (
            "Nice effort! Add more explanation "
            "and a practical example."
        )

    else:
        return (
            "Try to explain your answer in more detail "
            "and include an example."
        )
def get_gemini_feedback(question, answer, role, experience):

    try:
        api_key = st.secrets["GEMINI_API_KEY"]

        client = genai.Client(api_key=api_key)

        prompt = f"""
You are a professional AI Interview Coach.

Job Role: {role}
Experience Level: {experience}

Interview Question: {question}

Candidate Answer: {answer}

Evaluate the answer and provide:

1. Score out of 10.
2. Strengths.
3. Weaknesses.
4. Grammar and communication feedback.
5. Suggestions for improvement.
6. A short example of a better answer.

Be supportive and beginner-friendly.
Evaluate answer quality, not just length.
"""

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        if response.text:
            return response.text

        return "Gemini did not return any text. Please try again."

    except Exception as e:
        return f"Gemini API Error: {str(e)}"


def reset_interview():
    st.session_state.answers = []
    st.session_state.question_index = 0
    st.session_state.finished = False
    st.session_state.last_feedback = None
    st.session_state.shuffled_questions = []
    st.session_state.timer_start = None
    st.session_state.timer_question_index = None
    st.session_state.interview_id += 1
    st.session_state.page = "Interview Setup"


def create_pdf(name, profile, answers):
    buffer = BytesIO()

    pdf = canvas.Canvas(buffer, pagesize=A4)

    page_width, page_height = A4
    y = page_height - 50

    scores = [get_score(item["answer"]) for item in answers]

    total = sum(scores)
    maximum = len(scores) * 10
    percentage = round(total / maximum * 100) if maximum else 0

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, y, "AI Interview Coach - Report")
    y -= 35

    pdf.setFont("Helvetica", 11)

    details = [
        f"Candidate: {name}",
        f"Job Role: {profile.get('role', '')}",
        f"Education: {profile.get('education', '')}",
        f"Experience: {profile.get('experience', '')}",
        f"Difficulty: {profile.get('difficulty', '')}",
        f"Questions Answered: {len(answers)}",
        f"Practice Score: {total}/{maximum}",
        f"Percentage: {percentage}%"
    ]

    for detail in details:
        pdf.drawString(50, y, detail)
        y -= 22

    y -= 15

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, y, "Interview Answers")
    y -= 25

    pdf.setFont("Helvetica", 10)

    for i, item in enumerate(answers):

        lines = [
          f"Question {i + 1}: {item['question']}",
          f"Answer: {item['answer']}",
          f"Practice Score: {scores[i]}/10",
          "GEMINI AI FEEDBACK:",
          item.get("feedback", "No AI feedback available.")
]
        

        for line in lines:
            wrapped_lines = textwrap.wrap(line, width=85)

            for part in wrapped_lines:

                if y < 55:
                    pdf.showPage()
                    y = page_height - 50
                    pdf.setFont("Helvetica", 10)

                pdf.drawString(50, y, part)
                y -= 16

        y -= 12

    pdf.save()
    buffer.seek(0)

    return buffer.getvalue()


# ==========================================
# DESIGN
# ==========================================

st.markdown("""
<style>

.stApp {
    background: linear-gradient(
        135deg,
        #10172d,
        #25204b,
        #111827
    );
    color: white;
}

[data-testid="stSidebar"] {
    background-color: #111827;
}

h1, h2, h3, p, label {
    color: white !important;
}

.hero {
    background: linear-gradient(
        120deg,
        #392b70,
        #17456b
    );
    padding: 35px;
    border-radius: 20px;
    margin-bottom: 25px;
}

.feature {
    background: rgba(255,255,255,0.08);
    padding: 22px;
    border-radius: 15px;
    border: 1px solid rgba(255,255,255,0.15);
    min-height: 150px;
}

.stButton button {
    background: #8064e9;
    color: white;
    border-radius: 10px;
    border: none;
    font-weight: bold;
}

.stDownloadButton button {
    background: #17456b;
    color: white;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("🎯 AI RECRUITER")
st.sidebar.caption("Your Interview Practice Platform")

pages = [
    "Home",
    "Interview Setup",
    "Interview Room",
    "Final Report",
    "Interview History"
]

selected_page = st.sidebar.radio(
    "Navigation",
    pages,
    index=pages.index(st.session_state.page)
)

st.session_state.page = selected_page

st.sidebar.markdown("---")
st.sidebar.info("Practice • Learn • Improve")
st.sidebar.markdown("---")
st.sidebar.caption("AI Interview Coach | Practice Edition")


# ==========================================
# HOME PAGE
# ==========================================

if st.session_state.page == "Home":

    st.markdown("""
    <div class="hero">
        <h1>Welcome to AI Interview Coach 🚀</h1>
        <h3>Your personal interview practice platform</h3>
        <p>
        Build confidence, practise answers and prepare
        for your dream job.
        </p>
    </div>
    """, unsafe_allow_html=True)

    history = st.session_state.interview_history

    total_interviews = len(history)

    total_questions = sum(
        len(interview["answers"])
        for interview in history
    )

    practice_scores = []

    for interview in history:
        for item in interview["answers"]:
            practice_scores.append(
                get_score(item["answer"])
            )

    average_score = (
        round(
            sum(practice_scores) /
            (len(practice_scores) * 10) * 100
        )
        if practice_scores else 0
    )

    st.subheader("📊 Your Dashboard Statistics")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Interviews", total_interviews)
    col2.metric("Questions Practised", total_questions)
    col3.metric("Average Practice Score", f"{average_score}%")

    st.markdown("---")

    st.subheader("📈 Interview Performance Progress")

    if practice_scores:

        chart_data = {
            "Question": [
                f"Q{i + 1}"
                for i in range(len(practice_scores))
            ],
            "Score": practice_scores
        }

        st.line_chart(
            chart_data,
            x="Question",
            y="Score"
        )

        st.caption(
            "Scores are based on answer length, "
            "not actual AI evaluation."
        )

    else:
        st.info(
            "Complete an interview to see your progress chart."
        )

    st.markdown("---")

    st.subheader("Explore Your Features")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="feature">
            <h3>🎤 Interview Practice</h3>
            <p>Practise professional interview questions.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="feature">
            <h3>📊 Performance Report</h3>
            <p>Review your practice and answer feedback.</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="feature">
            <h3>💡 Improvement Tips</h3>
            <p>Discover ways to improve your answers.</p>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    if st.button("Start Your Interview 🚀"):
        st.session_state.page = "Interview Setup"
        st.rerun()


# ==========================================
# INTERVIEW SETUP
# ==========================================

elif st.session_state.page == "Interview Setup":

    st.title("👤 Interview Setup")

    st.write("Enter your details before starting.")

    with st.form("profile_form"):

        name = st.text_input("Your Name")

        education = st.text_input("Your Education")

        role = st.selectbox(
            "Choose Job Role",
            [
                "Software Engineer",
                "Web Developer",
                "Data Analyst",
                "AI Engineer",
                "Other"
            ]
        )

        experience = st.selectbox(
            "Experience Level",
            [
                "Beginner",
                "Intermediate",
                "Experienced"
            ]
        )

        difficulty = st.selectbox(
            "🎯 Select Interview Difficulty",
            [
                "Easy",
                "Medium",
                "Hard"
            ]
        )

        profile_submitted = st.form_submit_button(
            "Save Profile"
        )

    if profile_submitted:

        if name.strip() and education.strip():

            st.session_state.profile = {
                "name": name.strip(),
                "education": education.strip(),
                "role": role,
                "experience": experience,
                "difficulty": difficulty
            }

            st.session_state.answers = []
            st.session_state.question_index = 0
            st.session_state.finished = False
            st.session_state.last_feedback = None
            st.session_state.shuffled_questions = []
            st.session_state.timer_start = None
            st.session_state.timer_question_index = None

            st.success("Profile saved successfully!")

        else:
            st.warning(
                "Please enter your name and education."
            )

    if st.session_state.profile:

        st.markdown("---")

        st.write(
            "Candidate:",
            st.session_state.profile["name"]
        )

        st.write(
            "Selected Role:",
            st.session_state.profile["role"]
        )

        if st.button("Enter Interview Room"):

            st.session_state.page = "Interview Room"
            st.rerun()


# ==========================================
# INTERVIEW ROOM
# ==========================================

elif st.session_state.page == "Interview Room":

    st.title("🎤 Interview Room")

    if not st.session_state.profile:

        st.warning(
            "Please complete Interview Setup first."
        )

    elif st.session_state.finished:

        st.success("Your interview is complete!")

        if st.button("View Final Report"):

            st.session_state.page = "Final Report"
            st.rerun()

    else:

        profile = st.session_state.profile

        if not st.session_state.shuffled_questions:

            st.session_state.shuffled_questions = random.sample(
                question_bank[profile["role"]],
                  5
)
            

        questions = st.session_state.shuffled_questions

        index = st.session_state.question_index

        st.write("Candidate:", profile["name"])
        st.write("Job Role:", profile["role"])
        st.write("Experience:", profile["experience"])
        st.write("Difficulty:", profile["difficulty"])

        st.progress(
            (index + 1) / len(questions)
        )

        st.subheader(
            f"Question {index + 1} of {len(questions)}"
        )

        st.info("⏱️ Time Limit: 60 Seconds")

        if st.session_state.timer_question_index != index:

            st.session_state.timer_question_index = index
            st.session_state.timer_start = time.time()

       # st_autorefresh(
           # interval=1000,
           # key=f"timer_{st.session_state.interview_id}_{index}"
       # )

        remaining_time = max(
            0,
            60 - int(
                time.time() - st.session_state.timer_start
            )
        )

        if remaining_time > 0:

            st.metric(
                "⏳ Time Remaining",
                f"{remaining_time} seconds"
            )

        else:

            st.warning(
                "⏰ Time is up! You can still submit your answer."
            )

        st.markdown(
            f"### {questions[index]}"
        )

        # PREVIOUS ANSWER FEEDBACK

        if st.session_state.last_feedback:
            st.markdown("---")
            st.subheader("💡 Gemini AI Answer Feedback")
            st.markdown(st.session_state.last_feedback)
            st.markdown("---")

        # ANSWER FORM

        with st.form(
            key=f"answer_form_{st.session_state.interview_id}_{index}"
        ):

            answer = st.text_area(
                "Your Answer",
                height=180,
                placeholder="Write your answer here..."
            )

            submitted = st.form_submit_button(
                "Submit Answer 🚀"
            )

        if submitted:

            if answer.strip():

                with st.spinner(
                    "🤖 Gemini AI is evaluating your answer..."
                ):

                    feedback = get_gemini_feedback(
                        questions[index],
                        answer.strip(),
                        profile["role"],
                        profile["experience"]
                    )

                # SAVE ANSWER AND FEEDBACK

                st.session_state.answers.append({
                    "question": questions[index],
                    "answer": answer.strip(),
                    "feedback": feedback
                })

                st.session_state.last_feedback = feedback

                # MOVE TO NEXT QUESTION

                if index + 1 < len(questions):

                    st.session_state.question_index += 1

                    st.session_state.timer_question_index = None
                    st.session_state.timer_start = None

                else:

                    st.session_state.finished = True

                    st.session_state.interview_history.append({
                        "name": profile["name"],
                        "role": profile["role"],
                        "education": profile["education"],
                        "experience": profile["experience"],
                        "difficulty": profile["difficulty"],
                        "answers": st.session_state.answers.copy()
                    })

                st.rerun()

            else:

                st.warning("Please write an answer first.")


# ==========================================
# FINAL REPORT
# ==========================================

elif st.session_state.page == "Final Report":

    st.title("📊 Interview Performance Report")

    st.write(
        "Your personalized interview practice analysis."
    )

    answers = st.session_state.answers

    if not answers:

        st.info(
            "Complete an interview to view your report."
        )

    else:

        scores = [
            get_score(item["answer"])
            for item in answers
        ]

        total = sum(scores)
        maximum = len(scores) * 10

        percentage = round(
            total / maximum * 100
        )

        name = st.session_state.profile["name"]

        st.subheader(
            f"Welcome, {name}! 🎉"
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Questions Answered",
            len(answers)
        )

        col2.metric(
            "Practice Score",
            f"{total}/{maximum}"
        )

        col3.metric(
            "Percentage",
            f"{percentage}%"
        )

        st.progress(percentage / 100)

        st.markdown("---")

        st.subheader("🏆 Performance Summary")

        if percentage >= 80:

            st.success(
                "Excellent practice! Keep maintaining your progress."
            )

            summary = (
                "Your answers generally contain more detail."
            )

        elif percentage >= 60:

            st.info(
                "Good effort! There is room for improvement."
            )

            summary = (
                "You are making progress. Keep developing your answers."
            )

        else:

            st.warning(
                "Keep practising. You can improve with preparation."
            )

            summary = (
                "Focus on giving clear and detailed answers."
            )

        st.write(summary)

        st.markdown("---")

        st.subheader("⭐ Strengths")

        strong_answers = sum(
            1 for score in scores if score >= 7
        )

        st.write(
            f"You gave {strong_answers} answer(s) "
            "with 7 or more practice points."
        )

        st.write("• You attempted the interview questions.")
        st.write("• You completed the interview practice.")
        st.write("• Keep building confidence in your responses.")

        st.markdown("---")

        st.subheader("⚠️ Areas for Improvement")

        weak_answers = sum(
            1 for score in scores if score <= 5
        )

        st.write(
            f"{weak_answers} answer(s) received "
            "5 or fewer practice points."
        )

        if weak_answers > 0:

            st.write(
                "• Add more relevant details to short answers."
            )

            st.write(
                "• Include examples from your studies or projects."
            )

            st.write(
                "• Organize answers with a clear beginning and conclusion."
            )

        else:

            st.write(
                "Continue practising to make your answers even clearer."
            )

        st.markdown("---")

        st.subheader("💡 Improvement Suggestions")

        st.info(
            "1. Practise common interview questions regularly.\n\n"
            "2. Use real examples to explain your skills.\n\n"
            "3. Keep your answers clear and relevant.\n\n"
            "4. Prepare a short introduction about yourself.\n\n"
            "5. Review your answers and practise again."
        )

        st.markdown("---")

        st.subheader("📝 Detailed Answer Review")

        for i, item in enumerate(answers):

            with st.expander(
                f"Question {i + 1} | Score: {scores[i]}/10"
            ):

                st.write("**Question:**")
                st.write(item["question"])

                st.write("**Your Answer:**")
                st.write(item["answer"])

                st.write(
                    "**Practice Score:**",
                    f"{scores[i]}/10"
                )
                if item.get("feedback"):
                    st.markdown("---")
                    st.subheader("🤖 Gemini AI Feedback")
                    st.markdown(item["feedback"])

                if scores[i] <= 5:

                    st.warning(
                        "Try adding more relevant details and examples."
                    )

                else:

                    st.success(
                        "Good practice attempt! Continue improving your answer."
                    )

        # PDF DOWNLOAD

        st.markdown("---")

        st.subheader(
            "📥 Download Your Interview Report"
        )

        pdf_data = create_pdf(
            name,
            st.session_state.profile,
            answers
        )

        st.download_button(
            label="⬇️ Download Interview Report PDF",
            data=pdf_data,
            file_name="Interview_Report.pdf",
            mime="application/pdf"
        )

        st.caption(
            "Note: Practice scores are based on answer length. "
"Gemini AI provides separate feedback on answer quality."
        )

        st.markdown("---")

        if st.button("🔄 Start New Interview"):

            reset_interview()
            st.rerun()


# ==========================================
# INTERVIEW HISTORY
# ==========================================

elif st.session_state.page == "Interview History":

    st.title("🕘 Interview History")

    st.write(
        "Review your previous interview sessions."
    )

    history = st.session_state.interview_history

    if not history:

        st.info(
            "No previous interviews found. "
            "Complete an interview first."
        )

    else:

        for i, interview in enumerate(reversed(history)):

            with st.expander(
                f"Interview {len(history) - i} - "
                f"{interview['name']} ({interview['role']})"
            ):

                st.write(
                    "**Candidate:**",
                    interview["name"]
                )

                st.write(
                    "**Job Role:**",
                    interview["role"]
                )

                st.write(
                    "**Education:**",
                    interview["education"]
                )

                st.write(
                    "**Questions Answered:**",
                    len(interview["answers"])
                )

                for j, answer in enumerate(interview["answers"]):

                    st.write(
                        f"**Question {j + 1}:**",
                        answer["question"]
                    )

                    st.write(
                        "**Answer:**",
                        answer["answer"]
                    )

                    st.write(
                        "**Practice Score:**",
                        f"{get_score(answer['answer'])}/10"
                    )