from streamlit_mic_recorder import speech_to_text


def get_voice_input(language="hi-IN"):

    text = speech_to_text(
        language=language,
        start_prompt="🎤 Start Speaking",
        stop_prompt="⏹️ Stop Recording",
        just_once=True,
        use_container_width=True,
        key="citizen_voice"
    )

    return text