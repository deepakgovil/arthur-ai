
import os
import requests
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

load_dotenv()

API_KEY = os.getenv("OPENROUTER_API_KEY")

app = FastAPI(title="ARTHUR AI", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str

@app.get("/")
def home():
    return {
        "name": "ARTHUR AI",
        "status": "Online",
        "founder": "Deepak Govil"
    }

@app.post("/api/chat")
def chat(request: ChatRequest):
    if not API_KEY:
        raise HTTPException(status_code=500, detail="API key missing")

    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "openrouter/free",
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are ARTHUR AI, created and owned by "
                            "Deepak Govil. Answer clearly and accurately."
                        )
                    },
                    {"role": "user", "content": request.message}
                ],
                "max_tokens": 700
            },
            timeout=90
        )
        response.raise_for_status()
        data = response.json()
        reply = data["choices"][0]["message"]["content"]

        return {
            "user_message": request.message,
            "reply": reply,
            "mode": "ai"
        }

    except requests.exceptions.RequestException:
        raise HTTPException(status_code=502, detail="AI connection failed")
    except (KeyError, IndexError, TypeError):
        raise HTTPException(status_code=502, detail="Invalid AI response")
