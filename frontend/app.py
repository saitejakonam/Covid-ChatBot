import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000/query"

st.title("🦠 COVID-19 AI FAQ Assistant 🤖")

if "history" not in st.session_state:
    st.session_state.history = []

query = st.text_input("🔍 Ask your question:")

if st.button("Get Answer"):
    if query:
        try:
            response = requests.post(API_URL, json={"query": query})

            if response.status_code == 200:
                try:
                    data = response.json()  # Parse JSON safely
                    question = data.get("question", "N/A")
                    faq_answer = data.get("faq_answer", "⚠️ Not relevant to COVID-19")
                    ai_answer = data.get("ai_answer", "⚠️ Not relevant to COVID-19")  # ✅ Ensure default value

                    # ✅ Ensure ai_answer is always a string before using `.replace()`
                    ai_answer = ai_answer if isinstance(ai_answer, str) else "⚠️ Not relevant to COVID-19"

                    # ✅ Format AI response properly (fixing NoneType error)
                    formatted_ai_answer = f"<span style='color:green; font-size:16px; font-weight:bold;'>{ai_answer.replace('\n', '<br>')}</span>"

                    # ✅ Store **exactly what was displayed in search results**
                    history_entry = {
                        "question": question,
                        "faq_answer": faq_answer,
                        "ai_answer": ai_answer
                    }
                    st.session_state.history.insert(0, history_entry)  # Add to history
                    st.session_state.history = st.session_state.history[:3]  # Keep only last 3

                    # ✅ Display Question
                    st.write("## 📌 **Question:**")
                    st.markdown(f"<p style='font-size:18px; font-weight:bold;'>👉 {question}</p>", unsafe_allow_html=True)

                    # ✅ Display FAQ Answer (Only if available)
                    if faq_answer and faq_answer != "⚠️ Not relevant to COVID-19":
                        st.write("## 📖 **FAQ Answer:**")
                        st.markdown(f"<p style='font-size:20px; color:blue; font-weight:bold;'>{faq_answer}</p>", unsafe_allow_html=True)

                    # ✅ Display AI-Enhanced Answer (Only if available)
                    if ai_answer and ai_answer != "⚠️ Not relevant to COVID-19":
                        st.write("## 🤖 **AI-Enhanced Answer:**")
                        st.markdown(formatted_ai_answer, unsafe_allow_html=True)  # ✅ Fully green AI response

                except requests.exceptions.JSONDecodeError:
                    st.error("⚠️ Error: Backend returned an invalid JSON response.")

            else:
                st.error(f"⚠️ Error {response.status_code}: {response.text}")

        except requests.exceptions.RequestException as e:
            st.error(f"⚠️ API Request Failed: {e}")

    else:
        st.warning("⚠️ Please enter a question.")

# ✅ Show last 3 queries exactly as displayed before
if st.session_state.history:
    st.write("---")
    st.write("## 🔄 **Recent Queries:**")
    for i, entry in enumerate(st.session_state.history):
        st.write(f"### {i+1}. 📌 **Question:** {entry['question']}")
        if entry["faq_answer"]:
            st.markdown(f"📖 **FAQ Answer:** <span style='font-size:16px; color:blue;'>{entry['faq_answer']}</span>", unsafe_allow_html=True)
        ai_answer_text = entry["ai_answer"] if isinstance(entry["ai_answer"], str) else "⚠️ Not relevant to COVID-19"
        st.markdown(f"🤖 **AI-Enhanced Answer:** <span style='color:green; font-size:16px; font-weight:bold;'>{ai_answer_text.replace('\n', '<br>')}</span>", unsafe_allow_html=True)  # ✅ Fully green AI response
        st.write("---")
