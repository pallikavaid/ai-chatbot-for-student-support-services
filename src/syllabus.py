"""Work out which branch and year a student is asking about."""
import re
from difflib import get_close_matches

BRANCHES = {"cse": "CSE", "cs": "CSE", "computer": "CSE", "ece": "ECE",
            "ec": "ECE", "electronics": "ECE", "ce": "CE", "civil": "CE",
            "mechanical": "ME", "mech": "ME", "me": "ME", "it": "IT",
            "information": "IT"}
YEARS = {"1": 1, "1st": 1, "first": 1, "2": 2, "2nd": 2, "second": 2,
         "3": 3, "3rd": 3, "third": 3, "4": 4, "4th": 4, "fourth": 4,
         "final": 4}
FILLER = {"year", "yr", "syllabus", "subjects", "subject", "engineering",
          "branch", "btech", "b", "tech", "science", "technology", "the",
          "of", "for", "sem", "semester", "please"}
SPELLINGS = ["mechanical", "civil", "computer", "electronics", "syllabus",
             "information", "science"]


def words_in(text):
    """Lowercase words, with small spelling mistakes corrected."""
    words = []
    for word in re.findall(r"[a-z0-9]+", text.lower()):
        if len(word) >= 5:
            word = (get_close_matches(word, SPELLINGS, 1, 0.8) or [word])[0]
        words.append(word)
    return words


def is_bare(words):
    """True for short messages such as 'me 3rd year' or 'civil'."""
    return bool(words) and all(
        w in BRANCHES or w in YEARS or w in FILLER
        or re.match(r"[1-8](st|nd|rd|th)?$", w) for w in words)


def find_branch(text):
    words = words_in(text)
    for i, word in enumerate(words):
        before = words[i - 1] if i else ""
        # "tell me" and "is it" are ordinary English, not branches
        if word == "me" and before in {"tell", "give", "show", "send", "help", "let"}:
            continue
        if word == "it" and not (is_bare(words) or re.search(r"\bIT\b", text)
                                 or words[i + 1:i + 2] == ["syllabus"]):
            continue
        if word == "me" and not (is_bare(words) or "syllabus" in words
                                 or "subjects" in words):
            continue
        if word in BRANCHES:
            return BRANCHES[word]
    return None


def find_year(text):
    words = words_in(text)
    for i, word in enumerate(words):
        near = words[max(i - 1, 0):i + 2]
        if "sem" in near or "semester" in near:
            number = re.match(r"([1-8])(st|nd|rd|th)?$", word)
            if number:
                return (int(number[1]) + 1) // 2
        if word in YEARS:
            return YEARS[word]
    return None


def parse(question, previous=""):
    """Return (is_syllabus_question, branch, year)."""
    words = words_in(question)
    branch, year = find_branch(question), find_year(question)
    asking = "syllabus" in words or (
        "subjects" in words and bool(branch or year)) or (
        is_bare(words) and bool(branch or year))
    if asking:
        branch = branch or find_branch(previous)
        year = year or find_year(previous)
    return asking, branch, year