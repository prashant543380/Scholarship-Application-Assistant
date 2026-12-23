
import json
import streamlit as st

from modules.voice_input import get_voice_input
from modules.voice_output import generate_voice

from modules.ai_engine import (
    process_user_input,
    load_service_data,
    reset_conversation
)

from modules.application_summary import (
    generate_application_summary,
    save_application_summary
)


# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Citizen Service AI",
    page_icon="🤖",
    layout="centered"
)


# --------------------------------
# SESSION STATE
# --------------------------------

if "user_message" not in st.session_state:
    st.session_state.user_message = ""

if "last_processed" not in st.session_state:
    st.session_state.last_processed = ""

if "assistant_response" not in st.session_state:
    st.session_state.assistant_response = ""

if "application_report" not in st.session_state:
    st.session_state.application_report = None


# --------------------------------
# HEADER
# --------------------------------

st.title("🤖 Citizen Service AI")

st.subheader("Scholarship Application Assistant")

st.write(
    "Speak naturally. I will help you "
    "navigate your scholarship journey."
)

st.divider()


# --------------------------------
# LANGUAGE SELECTION
# --------------------------------

language = st.selectbox(
    "Choose your language",
    ["English", "Hindi"]
)

language_code = {
    "English": "en-IN",
    "Hindi": "hi-IN"
}

tts_language = {
    "English": "en",
    "Hindi": "hi"
}


# --------------------------------
# VOICE INPUT
# --------------------------------

st.subheader("🎙️ Talk to your Assistant")

st.write("Click below and tell me what you need.")

voice_text = get_voice_input(
    language=language_code[language]
)

if voice_text:
    st.session_state.user_message = voice_text


# --------------------------------
# TEXT INPUT
# --------------------------------

user_text = st.text_area(
    "Your message:",
    key="user_message",
    placeholder="Speak or type your requirement..."
)


# --------------------------------
# PROCESS USER MESSAGE
# --------------------------------

if st.button("Send to AI Assistant", type="primary"):

    if user_text.strip():

        try:

            response = process_user_input(user_text)

            st.session_state.last_processed = user_text

            st.session_state.assistant_response = response

            st.session_state.application_report = None

            st.success("Your message has been processed!")

        except Exception as error:

            st.error(f"AI processing failed: {error}")


    else:

        st.warning("Please speak or enter your requirement.")


# --------------------------------
# AI RESPONSE
# --------------------------------

if st.session_state.assistant_response:

    st.subheader("🤖 AI Assistant")

    st.write(st.session_state.assistant_response)

    try:

        audio = generate_voice(
            st.session_state.assistant_response,
            language=tts_language[language]
        )

        st.audio(audio, format="audio/mp3")

    except Exception as error:

        st.warning(f"Voice generation failed: {error}")


# --------------------------------
# STUDENT PROFILE
# --------------------------------

st.divider()

st.subheader("📋 Your Student Profile")

data = load_service_data()

student_info = data["citizen_information"]

for field, value in student_info.items():

    if value:

        st.write(
            f"**{field.replace('_', ' ').title()}:** {value}"
        )


# --------------------------------
# PENDING INFORMATION
# --------------------------------

st.subheader("📝 Information Still Needed")

pending = data.get("profile_fields_pending", [])

if pending:

    for field in pending:
        st.write(f"• {field}")

else:

    st.success("Basic student profile collected!")


# --------------------------------
# APPLICATION READINESS REPORT
# --------------------------------

st.divider()

st.header("📑 Scholarship Application Readiness")

st.write(
    "Generate a mock application report using "
    "your collected student information."
)

if st.button("Generate Application Readiness Report"):

    try:

        summary = generate_application_summary()

        save_application_summary(summary)

        st.session_state.application_report = summary

        st.success("Application readiness report generated!")

    except Exception as error:

        st.error(f"Report generation failed: {error}")


# --------------------------------
# DISPLAY APPLICATION REPORT
# --------------------------------

summary = st.session_state.application_report

if summary:

    st.subheader("1. Student Information")

    st.json(summary["student_profile"])

    st.subheader("2. Missing Information")

    missing = summary["missing_information"]

    if missing:

        for field in missing:
            st.warning(field.replace("_", " ").title())

    else:

        st.success("Basic profile information collected.")

    st.subheader("3. Scholarship Service Pathway")

    pathway = summary["service_pathway"]

    st.write("Status:", pathway["status"])

    st.info(pathway["message"])

    if pathway.get("relevant_pages"):

        for page in pathway["relevant_pages"]:

            st.write(
                f"PDF Page {page['page']} | "
                f"Matched: {', '.join(page['matched_terms'])}"
            )

    st.subheader("4. Personalized Document Checklist")

    checklist = summary["document_checklist"]

    st.write("Status:", checklist["status"])

    if checklist["documents"]:

        for document in checklist["documents"]:

            st.write(
                f"- {document['document_name']} "
                f"({document['status']})"
            )

    else:

        st.info(checklist["message"])

    st.subheader("5. Recommended Next Action")

    st.info(summary["recommended_next_action"])

    st.subheader("6. Application Status")

    st.write(summary["application_status"])

    st.write("Official Verification:", summary["official_verification"])

    st.write("Submission Status:", summary["submission_status"])

    st.write("Referral Status:", summary["referral_status"])

    # Download mock application summary

    report_json = json.dumps(
        summary,
        indent=4,
        ensure_ascii=False
    )

    st.download_button(
        label="Download Application Summary",
        data=report_json,
        file_name="application_summary.json",
        mime="application/json"
    )


# --------------------------------
# CONVERSATION HISTORY
# --------------------------------

st.divider()

st.subheader("💬 Conversation History")

history = data.get("conversation_history", [])

for message in history:

    with st.chat_message(message["role"]):

        st.write(message["message"])


# --------------------------------
# RESET
# --------------------------------

st.divider()

if st.button("🔄 Start New Conversation"):

    reset_conversation()

    st.session_state.user_message = ""

    st.session_state.last_processed = ""

    st.session_state.assistant_response = ""

    st.session_state.application_report = None

    st.rerun()


st.caption(
    "Citizen Service AI | Scholarship Journey Prototype"
)
