import requests
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import os
from dotenv import load_dotenv

# ✅ Load FAQ dataset
df1 = pd.read_csv("https://raw.githubusercontent.com/sunlab-osu/covid-faq/refs/heads/main/data/FAQ_Bank.csv")
questions = df1["question"].fillna("").tolist()
answers = df1["answer"].fillna("").tolist()

# ✅ Generate question embeddings
vectorizer = TfidfVectorizer().fit(questions)
question_embeddings = vectorizer.transform(questions)

# ✅ Adjusted similarity threshold to improve accuracy
SIMILARITY_THRESHOLD = 0.5  

load_dotenv()
DIAL_API_KEY = os.getenv('DIAL_API_KEY')
DIAL_API_URL = "https://ai-proxy.lab.epam.com/openai/deployments/gpt-35-turbo/chat/completions"

def find_best_match(user_query):
    """Find the best matching FAQ question and ensure it's relevant."""
    query_vec = vectorizer.transform([user_query])  
    similarities = cosine_similarity(query_vec, question_embeddings).flatten()
    
    best_idx = np.argmax(similarities)  
    best_similarity = similarities[best_idx]

    print(f"🔍 Query Similarity Score: {best_similarity}")  

    # ✅ If similarity is below threshold, classify as unrelated
    if best_similarity >= SIMILARITY_THRESHOLD:
        return questions[best_idx], answers[best_idx]
    else:
        return None, None  

def generate_response(faq):
    """Generate AI-enhanced response while returning the FAQ answer correctly formatted."""
    
    payload = {
        "model": "gpt-35-turbo",
        "temperature": 0.7,
        "messages": [
            {"role": "user", "content": faq["question"] + "\n" + faq["answer"]}
        ]
    }
    
    headers = {
        "Api-Key": DIAL_API_KEY,
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(DIAL_API_URL, json=payload, headers=headers, timeout=10)

        if response.status_code == 200:
            data = response.json()
            ai_answer = data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()

            # ✅ If AI fails, fallback to FAQ answer
            return ai_answer if ai_answer else faq["answer"]

    except requests.exceptions.RequestException:
        return faq["answer"]  # ✅ Ensure fallback instead of crashing

    return faq["answer"]  


def get_faq_and_ai_response(user_query):
    """Fetch FAQ and AI-enhanced answers in a structured format."""
    best_question, best_answer = find_best_match(user_query)

    if best_question is None:
        return {
            "question": user_query,
            "faq_answer": "⚠️ Not relevant to COVID-19",
            "ai_answer": "⚠️ Not relevant to COVID-19"
        }

    ai_answer = generate_response({"question": best_question, "answer": best_answer})

    return {
        "question": best_question,
        "faq_answer": best_answer,
        "ai_answer": ai_answer
    }
