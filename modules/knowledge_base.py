
import json
from pathlib import Path
from pypdf import PdfReader


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

PDF_FILE = BASE_DIR / "data" / "raw" / "approved_information.pdf"

OUTPUT_FILE = (
    BASE_DIR / "data" / "processed" / "knowledge_base.json"
)



def extract_pdf_information():

    # Check if PDF exists
    if not PDF_FILE.exists():

        return {
            "status": "not_available",
            "message": "Approved information PDF not found.",
            "pages": []
        }

    # Check if PDF is empty
    if PDF_FILE.stat().st_size == 0:

        return {
            "status": "empty_file",
            "message": "PDF file is empty. Please upload a valid PDF.",
            "pages": []
        }

    try:

        reader = PdfReader(str(PDF_FILE))

        extracted_pages = []

        for page_number, page in enumerate(reader.pages, start=1):

            text = page.extract_text() or ""

            if text.strip():

                extracted_pages.append({
                    "page": page_number,
                    "content": text.strip()
                })

        return {
            "status": "success",
            "source": PDF_FILE.name,
            "total_pages": len(reader.pages),
            "pages": extracted_pages
        }

    except Exception as error:

        return {
            "status": "error",
            "message": str(error),
            "pages": []
        }


def save_knowledge_base(data):

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:

        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )


def load_knowledge_base():

    if not OUTPUT_FILE.exists():
        return None

    with open(OUTPUT_FILE, "r", encoding="utf-8") as file:

        return json.load(file)


def build_knowledge_base():

    data = extract_pdf_information()

    if data["status"] == "success":

        save_knowledge_base(data)

        print("Knowledge Base Created Successfully!")

        print("Total PDF Pages:", data["total_pages"])

        print("Extracted Pages:", len(data["pages"]))

    else:

        print("Knowledge Base Status:", data["status"])

        print(data.get("message", "No information available."))

    return data


if __name__ == "__main__":

    build_knowledge_base()
