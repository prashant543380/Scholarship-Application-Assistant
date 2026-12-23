
import json
from pathlib import Path

from modules.ai_engine import load_service_data
from modules.service_navigator import identify_service_pathway
from modules.document_generator import generate_document_checklist
from modules.information_checker import check_missing_information


BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_FILE = BASE_DIR / "outputs" / "application_summary.json"


def generate_application_summary():

    data = load_service_data()

    student_info = data["citizen_information"]

    # Check missing student information
    missing = check_missing_information()

    # Identify approved service pathway
    pathway = identify_service_pathway()

    # Generate document checklist
    checklist = generate_document_checklist()

    # Determine recommended next action
    if missing:

        next_action = (
            "Collect the missing student information: "
            + ", ".join(missing)
        )

    elif pathway["status"] != "information_found":

        next_action = (
            "Obtain the organiser-approved scholarship "
            "information pack before confirming the pathway."
        )

    elif checklist["status"] != "checklist_generated":

        next_action = (
            "Verify official document requirements using "
            "the approved information pack."
        )

    else:

        next_action = (
            "Review the service pathway and document checklist "
            "before proceeding with the mock application."
        )

    summary = {

        "application_type": "Scholarship Application",

        "application_mode": "Mock - Not Submitted",

        "student_profile": student_info,

        "missing_information": missing,

        "service_pathway": pathway,

        "document_checklist": checklist,

        "recommended_next_action": next_action,

        "application_status": "information_collection",

        "official_verification": "Pending",

        "submission_status": "Not Submitted",

        "referral_status": "Not Generated",

        "information_pack_status": (
            data.get("information_pack", {}).get(
                "status",
                "not_available"
            )
        )
    }

    return summary


def save_application_summary(summary):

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
            summary,
            file,
            indent=4,
            ensure_ascii=False
        )


if __name__ == "__main__":

    summary = generate_application_summary()

    save_application_summary(summary)

    print("\nSCHOLARSHIP APPLICATION SUMMARY")
    print("--------------------------------")

    print("\nStudent Profile:")

    for key, value in summary["student_profile"].items():
        print(f"{key}: {value or 'Not provided'}")

    print("\nMissing Information:")

    if summary["missing_information"]:

        for item in summary["missing_information"]:
            print("-", item)

    else:
        print("Basic profile fields collected.")

    print("\nRecommended Next Action:")
    print(summary["recommended_next_action"])

    print("\nApplication Status:")
    print(summary["application_status"])

    print("\nSubmission Status:")
    print(summary["submission_status"])

    print("\nOfficial Verification:")
    print(summary["official_verification"])

    print("\nSummary saved at:")
    print(OUTPUT_FILE)
