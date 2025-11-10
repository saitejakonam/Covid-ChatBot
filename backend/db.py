import faiss
import numpy as np
import pandas as pd
from openai import AzureOpenAI
from backend.utils import load_faq_data
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import os
from dotenv import load_dotenv

# Load FAQ Data from CSV
FAQ_DATA = load_faq_data("data/FAQ_Bank.csv")

load_dotenv()

# Set up OpenAI client
client = AzureOpenAI(
    api_key = os.getenv('DIAL_API_KEY'),
    api_version="2024-02-01",
    azure_endpoint="https://ai-proxy.lab.epam.com"
)

# Path to store cached embeddings
EMBEDDING_CACHE_PATH = "data/FAQ_Bank_Embeddings.csv"


def get_embedding(text):
    try:
        print(f"🔄 Fetching embedding for: {text[:30]}...")  # Print first 30 chars
        response = client.embeddings.create(
            model="text-embedding-ada-002",
            input=[text]
        )
        print(f"✅ Successfully got embedding for: {text[:30]}...")
        return response.data[0].embedding
    except Exception as e:
        print(f"🚨 OpenAI Embedding Error: {e}")
        return None  # Prevent crash



# Load embeddings
EMBEDDING_CACHE_PATH = "data/FAQ_Bank_Embeddings.csv"
if os.path.exists(EMBEDDING_CACHE_PATH):
    EMBEDDINGS_DF = pd.read_csv(EMBEDDING_CACHE_PATH)
    EMBEDDINGS = EMBEDDINGS_DF.iloc[:, 1:].values.tolist()
else:
    EMBEDDINGS = [get_embedding(row["question"]) for _, row in FAQ_DATA.iterrows()]
    EMBEDDINGS_DF = pd.DataFrame(EMBEDDINGS)
    EMBEDDINGS_DF.insert(0, "question", FAQ_DATA["question"])
    EMBEDDINGS_DF.to_csv(EMBEDDING_CACHE_PATH, index=False)

# Initialize FAISS index
index = faiss.IndexFlatL2(len(EMBEDDINGS[0]))
index.add(np.array(EMBEDDINGS, dtype=np.float32))

# TF-IDF Vectorizer for similarity checks
vectorizer = TfidfVectorizer().fit(FAQ_DATA["question"].tolist())
question_embeddings = vectorizer.transform(FAQ_DATA["question"].tolist())

def search_faq(query, threshold=0.3):
    """Find the most relevant FAQ with a similarity threshold."""
    query_embedding = np.array([get_embedding(query)], dtype=np.float32)
    _, idx = index.search(query_embedding, 1)

    if idx[0][0] >= len(FAQ_DATA):
        return None  # No match found

    best_match = FAQ_DATA.iloc[idx[0][0]].to_dict()

    # Compute similarity score using TF-IDF
    query_vec = vectorizer.transform([query])
    similarities = cosine_similarity(query_vec, question_embeddings).flatten()
    best_similarity = similarities[idx[0][0]]

    print(f"🔍 Query Similarity Score: {best_similarity}")

    # Reject if similarity is too low
    if best_similarity < threshold:
        return None

    return best_match
