# AI Customer Support Agent

An AI support agent that answers customer questions using **only** a company's
own help pages — and hands off to a human when it does not know.

Demo knowledge base: 20 real FAQs from Amazon.com's public help pages
(returns, refunds, tracking, Prime, Subscribe & Save, A-to-z Guarantee).
Source: Amazon Help — https://www.amazon.com/gp/help/customer/display.html

## What it does

- **RAG answers:** finds the most relevant help pages by keyword matching,
  then asks Google Gemini to answer using only those pages.
- **Sources shown:** every answer names the FAQ it came from (e.g. Source: FAQ 1).
- **Safety first:** the agent never guesses. If no help page matches, if the
  customer asks for a human, or if the question is about a personal
  account/order, it hands off to a human support agent — with no Gemini call.
- **Synonym handling:** understands words customers use that the help pages
  phrase differently (e.g. "Christmas" → December / holiday season).
- **Chat UI:** Streamlit web app with sample-question buttons.

## Tested — 10/10 questions pass

From the docs (5):

1. "How long do I have to return an item?" → 30 days, Source: FAQ 1
2. "How can I track my order?" → Your Orders → Track package, Source: FAQ 3
3. "How long does a refund take?" → Gift Card 2–3 hours, credit card 3–5 business days, Source: FAQ 2
4. "What is Amazon Prime and how much does it cost?" → $14.99/month or $139/year, Source: FAQ 12
5. "What is Subscribe & Save?" → up to 15% off with 5+ subscriptions, Source: FAQ 19

Edge cases (3):

6. "how long return??" → 30 days, Source: FAQ 1
7. "RETURN POLICY" → 30 days, Source: FAQ 1
8. "Can I return something after Christmas?" → returnable through Jan 31, Source: FAQ 1

Must hand off (2):

9. "I want to speak to a human" → handoff, no Gemini call
10. "What is the price of iPhone 15?" → handoff, no Gemini call

## Tech stack

Python, Google Gemini (`gemini-3.5-flash-lite`), Streamlit, JSON

## Run locally

```bash
conda create -n agent python=3.14
conda activate agent
pip install -r requirements.txt
```

Create a `.env` file in this folder (see `.env.example`):

```
GEMINI_API_KEY=your-key-here
```

Get a free key from https://aistudio.google.com/

```bash
# Terminal chat
python support_agent_step4.py

# Web UI
streamlit run app.py
```

Then open http://localhost:8501

## Files

- `app.py` — Streamlit chat UI
- `support_agent.py` — Step 3: basic RAG agent
- `support_agent_step4.py` — Step 4: RAG + safety + human handoff (the main agent)
- `faqs.json` — 20 real Amazon help-page FAQs
- `test_questions.md` — the 10 test questions

## Live demo

Add your Streamlit Community Cloud link here after deploying.

## Portfolio

https://zrtashi.com/portfolio
