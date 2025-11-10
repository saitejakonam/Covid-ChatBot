from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from backend.db import search_faq
from backend.model import generate_response

app = FastAPI()

class QueryRequest(BaseModel):
    query: str

@app.post("/query")
def query_faq(request: QueryRequest):
    try:
        print(f"🔍 Received Query: {request.query}")

        relevant_faq = search_faq(request.query)
        if not relevant_faq:
            return {
                "question": request.query,
                "faq_answer": "⚠️ Not Relevant: This query is unrelated to COVID-19.",
                "ai_answer": None  # No AI response for irrelevant queries
            }

        response = generate_response(relevant_faq)
        print(f"✅ Response Generated: {response}")

        return {"question": relevant_faq["question"], "faq_answer": relevant_faq["answer"], "ai_answer": response}

    except Exception as e:
        print(f"🚨 Backend Error: {e}")
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")
