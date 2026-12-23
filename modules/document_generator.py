
import json
from pathlib import Path

from modules.ai_engine import load_service_data


BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_FILE = (
    BASE_DIR / "outputs" / "document_checklist.json"
)


def load_approved_requirements():

    requirements_file = (
        BASE_DIR / "data" / "processed" /
        "approved_requirements.json"
    )

    if not requirements_file.exists():
        return None

    with open(
        requirements_file,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def generate_document_checklist():

    data = load_service_data()

    student_info = data["citizen_information"]

    approved_data = load_approved_requirements()

    # Do not invent official document requirements
    if not approved_data or not approved_data.get("verified"):

        return {
            "status": "awaiting_approved_information",
            "student_profile": student_info,
            "documents": [],
            "message": (
                "Official document requirements cannot "
                "be confirmed because verified "
                "organiser-approved information "
                "is not available."
            )
        }

    documents = approved_data.get("documents", [])

    checklist = []

    for document in documents:

        checklist.append({
            "document_name": document["name"],
            "mandatory": document["mandatory"],
            "status": "pending"
        })

    return {
        "status": "checklist_generated",
        "student_profile": student_info,
        "documents": checklist,
        "message": "Verified document checklist generated."
    }


def save_checklist(result):

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            result,
            file,
            indent=4,
            ensure_ascii=False
        )


if __name__ == "__main__":

    result = generate_document_checklist()

    save_checklist(result)

    print("\nPERSONALIZED DOCUMENT CHECKLIST")
    print("--------------------------------")

    print("Status:", result["status"])

    print(result["message"])

    for document in result["documents"]:

        print(
            document["document_name"],
            "-",
            document["status"]
        )
