import os
import edge_tts
from config import TEMP_DIR

# Default voice - natural sounding English
DEFAULT_VOICE = "en-US-ChristopherNeural"

# Available voice options (all free, powered by Microsoft Edge TTS)
AVAILABLE_VOICES = {
    "male_us": "en-US-ChristopherNeural",
    "female_us": "en-US-JennyNeural",
    "male_uk": "en-GB-RyanNeural",
    "female_uk": "en-GB-SoniaNeural",
    "male_au": "en-AU-WilliamNeural",
    "female_au": "en-AU-NatashaNeural",
    "male_in": "en-IN-PrabhatNeural",
    "female_in": "en-IN-NeerjaNeural",
}


async def generate_voiceover(
    text: str,
    scene_number: int,
    job_id: str,
    voice: str = DEFAULT_VOICE,
    rate: str = "+10%"
) -> str:
    """Generate a voiceover audio clip using Edge-TTS (free, no API key)."""

    job_dir = os.path.join(TEMP_DIR, job_id)
    os.makedirs(job_dir, exist_ok=True)
    audio_path = os.path.join(job_dir, f"voice_{scene_number}.mp3")

    communicate = edge_tts.Communicate(text, voice, rate=rate)
    await communicate.save(audio_path)

    return audio_path


async def generate_all_voiceovers(
    narrations: list[dict],
    job_id: str,
    voice: str = DEFAULT_VOICE
) -> list[str]:
    """Generate voiceovers for all scenes."""

    paths = []
    for narration_data in narrations:
        try:
            path = await generate_voiceover(
                text=narration_data["text"],
                scene_number=narration_data["scene_number"],
                job_id=job_id,
                voice=voice
            )
            paths.append(path)
        except Exception as e:
            print(f"Failed to generate voiceover for scene {narration_data['scene_number']}: {e}")
            paths.append(None)

    return paths


async def list_voices() -> list[dict]:
    """List all available Edge-TTS voices."""
    voices = await edge_tts.list_voices()
    english_voices = [v for v in voices if v["Locale"].startswith("en-")]
    return [
        {
            "id": v["ShortName"],
            "name": v["FriendlyName"],
            "gender": v["Gender"],
            "locale": v["Locale"]
        }
        for v in english_voices
    ]
