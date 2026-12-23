
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai


# Project configuration
BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")

client = genai.Client(api_key=api_key)

MODEL = "gemini-3.5-flash-lite"

DATA_FILE = (
    BASE_DIR / "data" / "processed" / "service_data.json"
)


# Load student information
def load_service_data():

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


# Save student information
def save_service_data(data):

    with open(DATA_FILE, "w", encoding="utf-8") as file:

        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )


# Conversation memory
conversation_history = []


def process_user_input(user_message):

    global conversation_history

    data = load_service_data()

    student_info = data.get("citizen_information", {})

    system_prompt = f"""
You are a friendly Scholarship Application Assistant.

Your responsibilities:

1. Understand Hindi, English and Hinglish.
2. Understand the citizen's scholarship needs.
3. Ask one relevant follow-up question at a time.
4. Maintain conversation context.
5. Help collect necessary student information.
6. Never invent scholarship eligibility criteria.
7. Never invent mandatory documents.
8. Use only verified organiser-approved information
   for official scholarship guidance.
9. If the approved information pack is unavailable,
   clearly explain this limitation.
10. Never claim to approve or submit an application.

Current student profile:

{json.dumps(student_info, ensure_ascii=False)}

Keep responses simple, polite and conversational.
"""

    conversation_history.append({
        "role": "user",
        "message": user_message
    })

    # Keep recent conversation context
    recent_history = conversation_history[-10:]

    conversation_text = "\n".join(
        f"{item['role']}: {item['message']}"
        for item in recent_history
    )
    response = client.models.generate_content(
    model=MODEL,
    contents=(
        system_prompt
        + "\n\nConversation:\n"
        + conversation_text
        + "\n\nAssistant:"))
    ai_response = response.text
    try:
        extract_student_information(user_message)
    except Exception as e:
        print("Information extraction error:", e)
    conversation_history.append({
    "role": "assistant",
    "message": ai_response})
    return ai_response
    



def reset_conversation():

    global conversation_history

    conversation_history = []


def extract_student_information(user_message):

    data = load_service_data()

    prompt = f"""
Extract student information from this message.

Return ONLY valid JSON using these fields:

{{
    "student_name": null,
    "course": null,
    "college_name": null,
    "academic_year": null,
    "state": null,
    "scholarship_name": null
}}

Rules:
- Extract only information explicitly provided.
- Use null for information not mentioned.
- Never guess missing details.
- Preserve the original meaning.

Citizen message:
{user_message}
"""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config={
            "response_mime_type": "application/json"
        }
    )

    extracted = json.loads(response.text)

    student_info = data["citizen_information"]

    for field, value in extracted.items():

        if value is not None and field in student_info:

            student_info[field] = value

    save_service_data(data)

    return student_info



if __name__ == "__main__":

    print("Gemini Scholarship Assistant Started!")

    while True:

        message = input("\nCitizen: ")

        if message.lower() in ["exit", "quit"]:
            break

        answer = process_user_input(message)

        print("\nAI Assistant:", answer)

    
