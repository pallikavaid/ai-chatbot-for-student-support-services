"""Ace: AI Chatbot for Student Support Services."""
import csv
import time
from itertools import chain

import streamlit as st

from src.chatbot import answer_stream
from src.ingest import DATA, ROOT, build_index
from src.ui import CSS, DOTS, HERO

st.set_page_config(page_title="Ace | Student Support", page_icon="🎓")
st.markdown(CSS + HERO, unsafe_allow_html=True)


@st.cache_resource(show_spinner="Ace is reading the documents...")
def load_index():
    return build_index()


@st.cache_resource
def answer_cache():
    return {}


def log(filename, row):
    with open(ROOT / filename, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([time.strftime("%Y-%m-%d %H:%M:%S"), *row])


collection = load_index()
history = st.session_state.setdefault("history", [])

with st.sidebar:
    st.header("Settings")
    language = st.selectbox("Answer language", ["English", "Hindi", "Hinglish"])
    detailed = st.toggle("Detailed answers")
    st.subheader("Documents")
    for pdf in sorted(DATA.glob("*.pdf")):
        with open(pdf, "rb") as f:
            st.download_button(pdf.stem.replace("_", " "), f.read(), pdf.name)
    st.subheader("Chat")
    chat = "\n\n".join(f"Q: {m['q']}\nA: {m['a']}" for m in history)
    st.download_button("Download chat", chat, "ace_chat.txt",
                       disabled=not history)
    if st.button("New chat"):
        history.clear()
        st.rerun()
    st.caption("Confirm important dates with official notices.")


def save_feedback(i):
    score = st.session_state[f"fb{i}"]
    if score is not None:
        log("feedback.csv", [history[i]["q"], "up" if score else "down"])


for i, m in enumerate(history):
    st.chat_message("user").markdown(m["q"])
    with st.chat_message("assistant", avatar="🎓"):
        st.markdown(m["a"])
        st.caption(f"Answered in {m['secs']:.1f} seconds")
        if m["sources"]:
            with st.expander("Sources searched"):
                for s in m["sources"]:
                    st.markdown(f"**{s['label']}**")
                    st.caption(s["text"])
        st.feedback("thumbs", key=f"fb{i}", on_change=save_feedback, args=(i,))

picked = None
if not history:
    ideas = ["📅 When are the CIA exams?", "🚫 What is the detention rule?",
             "➕ How do grace marks work?", "📝 How does revaluation work?",
             "📚 What is in my syllabus?", "🪔 When is the Deepavali break?"]
    cols = st.columns(2)
    for i, idea in enumerate(ideas):
        if cols[i % 2].button(idea):
            picked = idea[2:]

question = st.chat_input("Ask Ace anything about college") or picked
if question:
    previous = history[-1]["q"] if history else ""
    key = (question.lower().strip(), previous, language, detailed)
    st.chat_message("user").markdown(question)
    with st.chat_message("assistant", avatar="🎓"):
        start = time.time()
        try:
            if key in answer_cache():
                reply, sources = answer_cache()[key]
            else:
                waiting = st.empty()
                waiting.markdown(DOTS, unsafe_allow_html=True)
                stream, sources = answer_stream(
                    question, collection, previous, language, detailed)
                first = next(stream, "")
                waiting.empty()
                reply = st.write_stream(chain([first], stream))
                if "don't know" not in reply:
                    answer_cache()[key] = (reply, sources)
        except Exception as error:
            print(error)
            st.error("Ace couldn't reach the AI service. Please ask again.")
            st.stop()
    log("chat_logs.csv", [question, reply])
    history.append({"q": question, "a": reply, "sources": sources,
                    "secs": time.time() - start})
    st.rerun()