
import os
import streamlit as st
from dotenv import load_dotenv
from google import genai

load_dotenv()

st.set_page_config(
    page_title="AI Interview Coach",
    page_icon="🎯",
    layout="centered"
)

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    api_key = st.secrets.get("GEMINI_API_KEY", "")

if not api_key:
    st.error("API key not configured.")
    st.stop()

client = genai.Client(api_key=api_key)
MODEL = "gemini-3.1-flash-lite"

def ask_ai(prompt):
    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )
    return response.text

st.title("🎯 AI Interview Coach")
st.caption("Prepare for your first AI-related business interview.")

st.write(
    "Answer two interview questions and receive "
    "personalized feedback on your AI knowledge."
)

if "messages" not in st.session_state:
    st.session_state.messages = []

if "stage" not in st.session_state:
    st.session_state.stage = 0

if st.button("Start new interview", type="primary"):
    try:
        with st.spinner("Preparing your interview..."):
            question = ask_ai(
                "Act as a recruiter interviewing a candidate "
                "for an entry-level business position involving AI. "
                "Ask one question testing basic AI knowledge. "
                "Use clear English. Output only the question."
            )

        st.session_state.messages = [
            {"role": "assistant", "content": question}
        ]
        st.session_state.stage = 1

    except Exception:
        st.error("Could not start the interview. Please try again.")

st.progress(st.session_state.stage / 3)

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if st.session_state.stage in [1, 2]:

    answer = st.chat_input("Type your answer here...")

    if answer:
        history = st.session_state.messages + [
            {"role": "user", "content": answer}
        ]

        transcript = "\n".join(
            f"{m['role']}: {m['content']}"
            for m in history
        )

        if st.session_state.stage == 1:
            prompt = (
                "You are an AI job interviewer. "
                "Based on the interview below, ask one "
                "slightly more difficult AI question, preferably "
                "related to a practical business application. "
                "Do not give feedback yet. "
                "Output only the second question.\n\n"
                + transcript
            )
        else:
            prompt = (
                "Evaluate the candidate's answers in this "
                "AI job interview. Provide accurate and "
                "constructive feedback in clear English. "
                "Use these headings:\n"
                "1. Strengths\n"
                "2. Knowledge gaps\n"
                "3. Incorrect or incomplete answers\n"
                "4. Recommendations for further study\n"
                "Do not invent mistakes. Explain corrections "
                "and distinguish correct from incorrect answers.\n\n"
                + transcript
            )

        try:
            with st.spinner("Interviewer is thinking..."):
                reply = ask_ai(prompt)

            st.session_state.messages = history + [
                {"role": "assistant", "content": reply}
            ]

            st.session_state.stage += 1
            st.rerun()

        except Exception:
            st.error("Something went wrong. Please submit your answer again.")

if st.session_state.stage == 3:
    st.success("Interview completed!")

    transcript = "\n\n".join(
        f"{'Interviewer' if m['role'] == 'assistant' else 'Candidate'}:\n"
        f"{m['content']}"
        for m in st.session_state.messages
    )

    st.download_button(
        label="Download interview transcript",
        data=transcript,
        file_name="website_interview_transcript.txt",
        mime="text/plain"
    )
