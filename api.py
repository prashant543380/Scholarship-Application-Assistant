from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from modules.ai_engine import (
    process_user_input,
    load_service_data,
    reset_conversation
)

app = FastAPI(
    title="Scholarship Application Assistant API"
)

# Allow local frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:5500",
    "http://127.0.0.1:5500",
    "http://localhost:5501",
    "http://127.0.0.1:5501"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"]
)


class ChatRequest(BaseModel):
    message: str
    language: str = "English"


@app.get("/health")
def health():
    return {
        "status": "running",
        "message": "ScholarAI API is ready!"
    }


@app.post("/api/chat")
def chat(request: ChatRequest):

    if not request.message.strip():
        return {
            "response": "Please enter a message."
        }

    try:

        response = process_user_input(
            request.message
        )

        return {
            "response": response
        }

    except Exception as error:

        print("API Error:", error)

        return {
            "response": "Sorry, something went wrong. Please try again."
        }


@app.get("/api/profile")
def profile():

    data = load_service_data()

    return data


@app.post("/api/reset")
def reset():

    reset_conversation()

    return {
        "status": "success",
        "message": "Conversation reset successfully."
    }

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"

app.mount(
    "/",
    StaticFiles(
        directory=str(FRONTEND_DIR),
        html=True
    ),
    name="frontend"
)