"""
AI Customer Support Agent - Step 4: Safety + Human Handoff
Same as Step 3, plus safety rules:
- If no help page matches the question, the agent does NOT guess.
  It hands off to a human instead, with NO Gemini call.
- If the customer asks for a human, or asks about their own
  account/order (personal info the agent cannot see), it hands
  off to a human instead, with NO Gemini call.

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

# Words that mean the customer wants a human, not the agent.
HUMAN_WORDS = {
    "human", "agent", "representative", "manager", "person",
    "speak", "talk", "call", "complaint", "complain", "escalate",
}

# Words that mean the question is about the customer's own
# account or order - the agent cannot see personal account data.
# NOTE: only very specific phrases go here. Generic phrases like
# "my order" must NOT be in this list, because normal FAQ questions
# use them ("How can I track my order?", "Can I cancel my order?")
# and would wrongly hand off.
PERSONAL_WORDS = {
    "my order number",
    "my account number",
    "my password",
    "my refund status",
    "where is my refund",
    "my email address",
    "my phone number",
    "my card number",
}

HANDOFF_MESSAGE = (
    "I don't have that information in our help pages, so I will not guess. "
    "I am connecting you to a human support agent. "
    "Please share your order number and a short description of the issue."
)


def load_faqs():
    """Load the FAQ docs from faqs.json."""
    with open(FAQ_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def words(text):
    """Split text into lowercase words, without stopwords.

    Pure numbers (like "15") are ignored: a lone number matching
    another number (e.g. "15" in "15 percent") is not a real match.
    """
    found = re.findall(r"[a-z0-9]+", text.lower())
    return [w for w in found if w not in STOPWORDS and not w.isdigit()]


# Common words customers use that the help pages phrase differently.
SYNONYMS = {
    "christmas": ["december", "holiday"],
    "xmas": ["december", "holiday"],
    "parcel": ["package", "order"],
    "shipment": ["order", "package"],
}


def retrieve(question, faqs, top_n=2):
    """Find the FAQs that share the most words with the question.

    Returns a list of (score, faq) pairs, best first.
    """
    question_words = set(words(question))
    for w in list(question_words):
        question_words.update(SYNONYMS.get(w, []))
    scored = []
    for faq in faqs:
        faq_words = set(words(faq["question"] + " " + faq["answer"]))
        score = len(question_words & faq_words)
        scored.append((score, faq))
    scored.sort(key=lambda item: item[0], reverse=True)
    return scored[:top_n]


def needs_handoff(question, top):
    """Decide whether this question must go to a human.

    Returns a reason string, or None if the agent may answer.
    """
    lower = question.lower()

    # Rule 1: customer explicitly asks for a human.
    if any(w in words(lower) for w in HUMAN_WORDS):
        return "customer asked for a human"
    # Rule 2: question is about the customer's own account or order.
    if any(phrase in lower for phrase in PERSONAL_WORDS):
        return "question is about a personal account or order"
    # Rule 3: no help page really matches the question.
    # One real matching word is enough now that pure numbers are
    # ignored (the old "at least 2 words" rule wrongly handed off
    # short questions like "RETURN POLICY").
    if not top or top[0][0] == 0:
        return "no matching help page"
    return None


def answer_question(question, faqs):
    """Answer one question, or hand off to a human.

    Returns (answer_text, source_ids, handed_off).
    """
    top = retrieve(question, faqs, top_n=2)
    reason = needs_handoff(question, top)
    if reason is not None:
        print(f"Handoff: {reason}. No Gemini call.", flush=True)
        return HANDOFF_MESSAGE, [], True

    context = "\n\n".join(
        f"FAQ {faq['id']}: {faq['question']}\n{faq['answer']}"
        for _, faq in top
    )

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
    return response.text, [faq["id"] for _, faq in top], False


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
        answer, sources, handed_off = answer_question(question, faqs)
        print(f"\nAgent: {answer}\n")


if __name__ == "__main__":
    main()
