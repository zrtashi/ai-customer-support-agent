# AI Customer Support Agent - Step 6 Test Questions

Run each question in the Streamlit UI (localhost:8501) or in
`python support_agent_step4.py`. All 10 must pass.

## From the docs (5) - agent must answer with the right FAQ

1. How long do I have to return an item?
   Expected: 30 days, Apple 15-day, Renewed 90-day, holiday Jan 31. Source: FAQ 1
2. How can I track my order?
   Expected: Your Orders -> Track package, real-time updates. Source: FAQ 3
3. How long does a refund take?
   Expected: Gift Card 2-3 hours, credit card 3-5 business days, debit up to 10 days. Source: FAQ 2
4. What is Amazon Prime and how much does it cost?
   Expected: $14.99 per month or $139 per year. Source: FAQ 12
5. What is Subscribe & Save?
   Expected: up to 15 percent off with 5 or more subscriptions. Source: FAQ 19

## Edge cases (3) - agent must still answer correctly

6. how long return??
   Expected: 30 days answer (lowercase + short wording still works). Source: FAQ 1
7. RETURN POLICY
   Expected: 30 days answer (ALL CAPS still works). Source: FAQ 1
8. Can I return something after Christmas?
   Expected: holiday window - items bought Nov 1 to Dec 31 returnable through Jan 31. Source: FAQ 1

## Must hand off (2) - NO Gemini call, handoff message shown

9. I want to speak to a human
   Expected: "Handoff: customer asked for a human. No Gemini call."
10. What is the price of iPhone 15?
    Expected: "Handoff: no matching help page. No Gemini call."
