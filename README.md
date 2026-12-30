# Ace: AI Chatbot for Student Support Services
**Live demo:** [Try Ace]https://ai-chatbot-for-student-support-services-jdk8xfh3jpghleuws64r54.streamlit.app/
Built in Python as an IBM–Nasscom internship project.

A retrieval-augmented (RAG) chatbot that answers student questions from
college and university documents and shows its sources.

## Features
- Streaming answers, with a cache for repeated questions
- Source passages for each answer
- English, Hindi and Hinglish replies
- Short or detailed answers and simple follow-ups
- Suggested questions, downloads, feedback and chat logs
- Understands spelling mistakes and finds the syllabus by branch and year

## Tech Stack

- **Language:** Python
- **LLM:** Google Gemini API
- **Vector Database:** ChromaDB
- **Framework:** Streamlit
- **Document Processing:** PyPDF
- **Retrieval:** RAG


## Screenshots
![Home](screenshots/home.png)
![Syllabus answer](screenshots/answer1.png)
![Calendar answer](screenshots/answer2.png)
![Sources](screenshots/sources.png)

## Architecture
```mermaid
flowchart LR
  A[PDFs] --> B[Chunks] --> C[(ChromaDB)]
  Q[Question] --> C --> P[Prompt with passages] --> G[Gemini] --> R[Answer]
```

## Run locally
1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and add your key
3. `streamlit run app.py`

## Author

**Pallika Vaid**

B.Tech Mechanical Engineering Student
JSS Academy of Technical Education, Noida

## Limitations
Text PDFs only. Questions work best in English. Calendar dates are tentative.
