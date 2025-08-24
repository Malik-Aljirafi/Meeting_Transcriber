import streamlit as st
import openai
import os
from dotenv import load_dotenv

# Load OpenAI API Key from .env file
load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")

st.set_page_config(page_title="Meeting Q&A Transcriber", layout="centered")
st.title("🎙️ Meeting Transcriber + Q&A")

# Initialize session state if not already present
if "transcript_text" not in st.session_state:
    st.session_state.transcript_text = ""
if "topics_summary" not in st.session_state:
    st.session_state.topics_summary = ""

# Upload audio file
audio_file = st.file_uploader("Upload your meeting audio file (MP3, WAV, M4A)", type=["mp3", "wav", "m4a"])

if audio_file is not None:
    st.audio(audio_file, format='audio/mp3')
    transcribe = st.button("Transcribe Meeting")

    # Only transcribe once
    if transcribe and not st.session_state.transcript_text:
        with st.spinner("Transcribing audio using Whisper..."):
            transcript = openai.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                language="en"
            )
            st.session_state.transcript_text = transcript.text
            st.success("✅ Transcription complete!")

# Show transcript and summarize topics
if st.session_state.transcript_text:
    st.text_area("Transcript:", st.session_state.transcript_text, height=300)

    # Only summarize once
    if not st.session_state.topics_summary:
        with st.spinner("Identifying important topics..."):
            topics_response = openai.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that lists key topics from meeting transcripts."},
                    {"role": "user", "content": f"List the important topics discussed in the following meeting transcript:\n\n{st.session_state.transcript_text}"}
                ],
                temperature=0.3,
                max_tokens=500
            )
            st.session_state.topics_summary = topics_response.choices[0].message.content

    st.markdown("**📌 Important Topics:**")
    st.write(st.session_state.topics_summary)

    # Ask questions
    st.subheader("🔎 Ask Questions About the Meeting")
    question = st.text_input("Type your question and press Enter to submit:", key="qa_input")

    if st.button("Submit Question") and question:
        with st.spinner("Thinking..."):
            response = openai.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant answering questions about meeting transcripts."},
                    {"role": "user", "content": f"Transcript:\n{st.session_state.transcript_text}\n\nQuestion: {question}"}
                ],
                temperature=0.3,
                max_tokens=800
            )
            answer = response.choices[0].message.content
            st.markdown("**Answer:**")
            st.write(answer)
