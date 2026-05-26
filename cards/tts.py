import os
from gtts import gTTS
from django.conf import settings


def generate_audio(word: str, lang: str = "en", user_id: int = 0) -> str:
    rel_path = f"tts/{user_id}/{word}.mp3"
    abs_path = os.path.join(settings.MEDIA_ROOT, rel_path)
    os.makedirs(os.path.dirname(abs_path), exist_ok=True)

    if not os.path.exists(abs_path):
        tts = gTTS(text=word, lang=lang, slow=False)
        tts.save(abs_path)

    return rel_path


def get_audio_url(word: str, lang: str = "en", user_id: int = 0) -> str:
    rel_path = generate_audio(word, lang, user_id)
    return os.path.join(settings.MEDIA_URL, rel_path)
