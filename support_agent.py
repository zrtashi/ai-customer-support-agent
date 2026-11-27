"""
AI Customer Support Agent - Step 3: Basic RAG
Answers customer questions using ONLY the FAQs in faqs.json (real Amazon help pages).
Shows which FAQ the answer came from.

Get a FREE Gemini API key from https://aistudio.google.com/
Put it in a file named .env in this same folder, like this:
GEMINI_API_KEY=your-key-here
"""

import json
import os
import re

from dotenv import load_dotenv
from google import genai

load_dotenv()

MODEL = "gemini-3.5-flash-lite"
FAQ_FILE = "faqs.json"

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "am", "be", "been",
    "i", "my", "me", "we", "our", "you", "your", "he", "she", "it",
    "do", "does", "did", "can", "could", "will", "would", "should",
    "how", "what", "when", "where", "why", "which", "who", "whom",
    "to", "of", "in", "on", "for", "with", "and", "or", "if", "then",
    "by", "at", "from", "as", "so", "up", "out", "about", "please",
}


def load_faqs():
    """Load the FAQ docs from faqs.json."""
    with open(FAQ_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def words(text):
    """Split text into lowercase words, without stopwords."""
    found = re.findall(r"[a-z0-9]+", text.lower())
    return [w for w in found if w not in STOPWORDS]


def retrieve(question, faqs, top_n=2):
    """Find the FAQs that share the most words with the question.

    Returns a list of (score, faq) pairs, best first.
    """
    question_words = set(words(question))
    scored = []
    for faq in faqs:
        faq_words = set(words(faq["question"] + " " + faq["answer"]))
        score = len(question_words & faq_words)
        scored.append((score, faq))
    scored.sort(key=lambda item: item[0], reverse=True)
    return scored[:top_n]


def answer_question(question, faqs):
    """Answer one question using only the retrieved FAQs.

    Returns (answer_text, source_ids).
    """
    top = retrieve(question, faqs, top_n=2)
    if not top or top[0][0] == 0:
        return None, []

    context = "\n\n".join(
        f"FAQ {faq['id']}: {faq['question']}\n{faq['answer']}"
        for _, faq in top
    )
    source_ids = [faq["id"] for _, faq in top]

    prompt = (
        "You are a friendly customer support agent for Amazon. "
        "Answer the customer's question using ONLY the help pages below. "
        "Do not add any fact that is not in the help pages. "
        "Keep the answer short and in simple words.\n"
        "At the very end of your answer, on a new line, write: "
        "Source: FAQ <id> (use the FAQ number you actually used).\n\n"
        f"Help pages:\n{context}\n\n"
        f"Customer question: {question}\n\n"
        "Answer:"
    )

    print("Calling Gemini, please wait 10-60 seconds...", flush=True)
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    response = client.models.generate_content(model=MODEL, contents=prompt)
    print("Gemini replied.", flush=True)
    return response.text, source_ids


def main():
    faqs = load_faqs()
    print(f"Loaded {len(faqs)} help pages from {FAQ_FILE}.")
    print("Ask a support question, or type 'exit' to stop.\n")
    while True:
        question = input("You: ").strip()
        if question.lower() in ("exit", "quit"):
            print("Goodbye!")
            break
        if not question:
            print("Please type a question first.")
            continue
        answer, sources = answer_question(question, faqs)
        if answer is None:
            print("Agent: No matching help page found for that question.")
            print("(Step 4 will add human handoff for questions like this.)\n")
        else:
            print(f"\nAgent: {answer}\n")


if __name__ == "__main__":
    main()
