
from modules.ai_engine import load_service_data


def check_missing_information():

    data = load_service_data()

    student_info = data["citizen_information"]

    # Required basic student profile fields
    required_profile_fields = [
        "student_name",
        "course",
        "academic_year",
        "college_name",
        "state"
    ]

    missing_fields = []

    for field in required_profile_fields:

        value = student_info.get(field)

        if value is None or str(value).strip() == "":
            missing_fields.append(field)

    return missing_fields


if __name__ == "__main__":

    missing = check_missing_information()

    print("\nINFORMATION CHECKER")
    print("-------------------------")

    if missing:

        print("Missing Information:")

        for field in missing:
            print("-", field.replace("_", " ").title())

    else:

        print("All basic student profile information is available.")
