"""Retrieve relevant passages and stream an answer from Gemini."""
import json

from dotenv import load_dotenv
from google import genai

from src.ingest import DATA
from src.syllabus import parse

load_dotenv()
client = genai.Client()
MODELS = ["gemini-3.5-flash-lite", "gemini-3.8-flash"]
GREETINGS = {"hi", "hello", "hey", "namaste"}
DATE_WORDS = ("calendar", "holiday", "break", "vacation", "deepavali", "diwali",
              "holi", "exam", "cia", "sessional", "fest", "when", "date")


def reply(text):
    return iter([text]), []


def understand(question, previous):
    """Fix spelling and use the last question to work out the meaning."""
    prompt = f"""A student is asking a college chatbot.
Previous question: {previous or "none"}
New question: {question}

Return JSON with these keys:
"text": the new question rewritten clearly, spelling fixed. Use the previous
question only if the new one is incomplete without it.
"syllabus": true if they want a syllabus or subject list, including a short
reply such as "civil first year" or "3".
"branch": "CSE", "ECE", "ME", "CE", "IT" or null. CE means civil.
"year": 1, 2, 3, 4 or null."""
    try:
        result = client.models.generate_content(
            model=MODELS[0], contents=prompt,
            config={"response_mime_type": "application/json"})
        data = json.loads(result.text)
        year = int(data["year"]) if data.get("year") else None
        return data["text"], bool(data["syllabus"]), data.get("branch"), year
    except Exception as error:
        print("understand:", error)
        return (question, *parse(question, previous))


def answer_stream(question, collection, previous="", language="English",
                  detailed=False):
    """Return (text stream, sources)."""
    if question.lower().strip(" !.") in GREETINGS:
        return reply("Hi! I'm Ace. Ask me about exams, attendance, "
                     "rules or your academic calendar.")

    question, syllabus, branch, year = understand(question, previous)
    query = asked = question
    where, pieces = None, []

    if syllabus:
        if not branch and year != 1:
            return reply("Which branch? CSE, ECE, ME, CE or IT.")
        if not year:
            return reply(f"Which year of {branch}? 1, 2, 3 or 4.")
        names = [p.name for p in
                 DATA.glob(f"Syllabus_{branch}_Year{year}*.pdf")]
        if not names and year == 1:
            names = [p.name for p in DATA.glob("Syllabus_ALL_Year1*.pdf")]
        if not names:
            return reply(f"I don't have the {branch} year {year} syllabus yet.")
        asked = query = f"List the {branch or ''} year {year} syllabus subjects"
        where = {"source": {"$in": names}}
        first = collection.get(where={"$and": [where, {"page": {"$lte": 3}}]})
        pieces = list(zip(first["documents"], first["metadatas"]))
    elif any(word in question.lower() for word in DATE_WORDS):
        # Read the whole calendar so no date is missed
        names = [p.name for p in DATA.glob("*.pdf")
                 if "calendar" in p.name.lower()]
        if names:
            calendar = collection.get(where={"source": {"$in": names}})
            pieces = list(zip(calendar["documents"], calendar["metadatas"]))

    found = collection.query(query_texts=[query], n_results=10, where=where)
    pieces += zip(found["documents"][0], found["metadatas"][0])

    sources, context, seen = [], "", set()
    for text, meta in pieces:
        if text in seen:
            continue
        seen.add(text)
        label = f"{meta['source']}, page {meta['page']}"
        context += f"[{label}]\n{text}\n\n"
        sources.append({"label": label, "text": text[:250]})

    length = "Explain fully with bullet points." if detailed else "Be brief."
    prompt = f"""You are Ace, a student support assistant.
"ME" means Mechanical Engineering and "CE" means Civil Engineering.
Deepavali and Diwali are the same festival.
Use only the context. If the answer is not there, say you don't know and
suggest asking the college office. Don't introduce yourself.
For a syllabus, list core subjects and labs semester by semester, then
electives, as short bullet lists. {length} Reply in {language}.
Calendar dates are tentative.

Previous question: {previous or "none"}
Context:
{context}
Question: {asked}"""

    def stream():
        for i, model in enumerate(MODELS):
            started = False
            try:
                for part in client.models.generate_content_stream(
                        model=model, contents=prompt):
                    if part.text:
                        started = True
                        yield part.text
                return
            except Exception as error:
                print(model, error)
                if started or i == len(MODELS) - 1:
                    raise

    return stream(), sources


def answer(question, collection):
    """Full answer as one string, used by test.py."""
    return "".join(answer_stream(question, collection)[0])