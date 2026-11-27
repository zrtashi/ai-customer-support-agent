"""AI Customer Support Agent - Step 5: Streamlit Chat UI.

Run with:  streamlit run app.py
Then open: http://localhost:8501
"""

import streamlit as st

from support_agent_step4 import answer_question, load_faqs

st.set_page_config(page_title="AI Customer Support Agent", layout="centered")

st.title("AI Customer Support Agent")
st.caption(
    "Ask about Amazon orders, returns, refunds and delivery. "
    "Answers come only from Amazon help pages, and the agent "
    "hands off to a human when it does not know."
)

if "faqs" not in st.session_state:
    st.session_state["faqs"] = load_faqs()
if "history" not in st.session_state:
    st.session_state["history"] = []
if "question" not in st.session_state:
    st.session_state["question"] = ""
if "clear_question" not in st.session_state:
    st.session_state["clear_question"] = False

# Clear the box BEFORE the text input widget is created.
# (Setting it after the widget exists raises
# StreamlitWidgetAlreadyInstantiatedError - same bug as Project 2.)
if st.session_state["clear_question"]:
    st.session_state["question"] = ""
    st.session_state["clear_question"] = False


def set_question(q):
    st.session_state["question"] = q


st.subheader("Try a sample question")
col1, col2 = st.columns(2)
with col1:
    st.button(
        "How long do I have to return an item?",
        on_click=set_question,
        args=("How long do I have to return an item?",),
        use_container_width=True,
    )
    st.button(
        "How long does a refund take?",
        on_click=set_question,
        args=("How long does a refund take?",),
        use_container_width=True,
    )
with col2:
    st.button(
        "How can I track my order?",
        on_click=set_question,
        args=("How can I track my order?",),
        use_container_width=True,
    )
    st.button(
        "I want to speak to a human",
        on_click=set_question,
        args=("I want to speak to a human",),
        use_container_width=True,
    )

st.text_input("Ask a support question:", key="question")
ask = st.button("Ask", type="primary")

if ask:
    question = st.session_state["question"].strip()
    if not question:
        st.warning("Please type a question first.")
    else:
        with st.spinner("Thinking... (Gemini can take 10-60 seconds)"):
            answer, sources, handed_off = answer_question(
                question, st.session_state["faqs"]
            )
        st.session_state["history"].append(
            {
                "question": question,
                "answer": answer,
                "sources": sources,
                "handed_off": handed_off,
            }
        )
        st.session_state["clear_question"] = True
        st.rerun()

for item in reversed(st.session_state["history"]):
    st.markdown(f"**You:** {item['question']}")
    if item["handed_off"]:
        st.warning("Handed off to a human agent.")
    st.markdown(f"**Agent:** {item['answer']}")
    if item["sources"]:
        st.caption(f"Source: FAQ {', '.join(str(s) for s in item['sources'])}")
    st.divider()
