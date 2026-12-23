from gtts import gTTS
from io import BytesIO


def generate_voice(text, language="hi"):

    audio_buffer = BytesIO()

    tts = gTTS(
        text=text,
        lang=language
    )

    tts.write_to_fp(audio_buffer)

    audio_buffer.seek(0)

    return audio_buffer