
import json
from pathlib import Path

from modules.knowledge_base import load_knowledge_base
from modules.ai_engine import load_service_data


BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_FILE = (
    BASE_DIR / "outputs" / "application_summary.json"
)


def identify_service_pathway():

    data = load_service_data()

    knowledge = load_knowledge_base()

    # Do not invent a pathway without approved information
    if not knowledge or knowledge.get("status") != "success":

        return {
            "status": "awaiting_approved_information",
            "service_name": "Scholarship Application Assistant",
            "pathway": None,
            "message": (
                "The organiser-approved information pack "
                "is not available. The official service "
                "pathway cannot yet be confirmed."
            )
        }

    # Basic keyword matching against approved PDF text
    student_info = data["citizen_information"]

    search_terms = [
        "scholarship",
        "application",
        "eligibility",
        "documents",
        "procedure"
    ]

    relevant_pages = []

    for page in knowledge.get("pages", []):

        content = page["content"].lower()

        matched_terms = [
            term for term in search_terms
            if term in content
        ]

        if matched_terms:

            relevant_pages.append({
                "page": page["page"],
                "matched_terms": matched_terms,
                "content": page["content"]
            })

    if not relevant_pages:

        return {
            "status": "no_relevant_information",
            "service_name": "Scholarship Application Assistant",
            "pathway": None,
            "message": "No relevant scholarship information found."
        }

    return {
        "status": "information_found",
        "service_name": "Scholarship Application Assistant",
        "student_profile": student_info,
        "relevant_pages": relevant_pages,
        "message": (
            "Relevant information found in the approved "
            "information pack. Review the cited pages "
            "before confirming the service pathway."
        )
    }


if __name__ == "__main__":

    result = identify_service_pathway()

    print("\nSCHOLARSHIP SERVICE NAVIGATOR")
    print("--------------------------------")

    print("Status:", result["status"])

    print("Message:", result["message"])

    if result.get("relevant_pages"):

        print("\nRelevant PDF Pages:")

        for page in result["relevant_pages"]:

            print("Page:", page["page"])
            print("Matched:", page["matched_terms"])
