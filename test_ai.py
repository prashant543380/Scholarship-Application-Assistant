
from modules.ai_engine import (
    process_user_input,
    reset_conversation
)

# Reset previous test information
reset_conversation()

# Simulated citizen conversation
messages = [
    "I want scholarship. I am a B.Tech second year student.",
    "NIT Raipur",
    "Chhattisgarh"
]

for message in messages:

    print("\nCitizen:", message)

    response = process_user_input(message)

    print("AI Assistant:", response)
