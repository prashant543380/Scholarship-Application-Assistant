
import json
import re
from pathlib import Path


# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = BASE_DIR / "data" / "processed" / "service_data.json"


# Information we want to collect
FIELD_ORDER = [
    "course",
    "academic_year",
    "college_name",
    "state"
]


FIELD_PROMPTS = {
    "course": "Which course are you currently studying?",
    "academic_year": "Which academic year are you currently in?",
    "college_name": "Which college are you studying in?",
    "state": "In which state is your college located?"
}


FIELD_NAMES = {
    "course": "Course",
    "academic_year": "Academic Year",
    "college_name": "College Name",
    "state": "State"
}


def load_service_data():

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    data.setdefault("conversation_history", [])
    data.setdefault("pending_field", None)
    data.setdefault("profile_fields_pending", [])

    for field in FIELD_ORDER:
        data["citizen_information"].setdefault(field, None)

    return data


def save_service_data(data):

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def extract_information(message, student_info):

    text = message.lower()

    extracted = []

    # Course extraction
    course_patterns = [
        (r"\b(b\.?\s*tech|btech)\b", "B.Tech"),
        (r"\b(b\.?\s*sc|bsc)\b", "B.Sc"),
        (r"\b(b\.?\s*com|bcom)\b", "B.Com"),
        (r"\b(m\.?\s*tech|mtech)\b", "M.Tech")
    ]

    if not student_info.get("course"):

        for pattern, course in course_patterns:

            if re.search(pattern, text):

                student_info["course"] = course
                extracted.append("course")
                break

    # Academic year extraction
    year_patterns = [
        (r"\b(first|1st)\s*[- ]?year\b", "First Year"),
        (r"\b(second|2nd)\s*[- ]?year\b", "Second Year"),
        (r"\b(third|3rd)\s*[- ]?year\b", "Third Year"),
        (r"\b(fourth|4th|final)\s*[- ]?year\b", "Fourth Year")
    ]

    if not student_info.get("academic_year"):

        for pattern, year in year_patterns:

            if re.search(pattern, text):

                student_info["academic_year"] = year
                extracted.append("academic_year")
                break

    return extracted


def process_user_input(user_message):

    if not user_message.strip():
        return "Please tell me something so I can help you."

    data = load_service_data()

    student_info = data["citizen_information"]

    # Remember previous question
    pending_field = data.get("pending_field")

    # Extract known information
    extracted = extract_information(
        user_message,
        student_info
    )

    # Save answer to the question asked previously
    if pending_field and not student_info.get(pending_field):

        if pending_field not in extracted:

            if not extracted:
                student_info[pending_field] = user_message.strip()

    # Find next missing field
    next_field = None

    for field in FIELD_ORDER:

        if not student_info.get(field):

            next_field = field
            break

    # Generate response
    if next_field:

        response = FIELD_PROMPTS[next_field]

        data["pending_field"] = next_field

        data["application_status"] = "information_collection"

    else:

        response = (
            "Thank you! I have collected your basic student profile. "
            "Your eligibility and official document requirements "
            "cannot be confirmed yet because the organiser-approved "
            "information pack is not available."
        )

        data["pending_field"] = None

        data["application_status"] = (
            "basic_profile_collected_pending_approved_pack"
        )

    # Track profile information still pending
    data["profile_fields_pending"] = [
        FIELD_NAMES[field]
        for field in FIELD_ORDER
        if not student_info.get(field)
    ]

    # Store conversation history
    data["conversation_history"].append({
        "role": "user",
        "message": user_message
    })

    data["conversation_history"].append({
        "role": "assistant",
        "message": response
    })

    save_service_data(data)

    return response


def reset_conversation():

    data = load_service_data()

    for field in data["citizen_information"]:
        data["citizen_information"][field] = None

    data["conversation_history"] = []
    data["pending_field"] = None
    data["profile_fields_pending"] = []

    data["application_status"] = "information_collection"

    data["missing_information"] = []
    data["document_checklist"] = []
    data["service_pathway"] = None

    save_service_data(data)
