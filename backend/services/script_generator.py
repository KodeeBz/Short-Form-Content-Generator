import json
import httpx
from models import ReelScript, SceneScript
from config import GROQ_API_KEY

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"


async def generate_script(prompt: str, num_scenes: int, style: str) -> ReelScript:
    """Use Groq (free Llama 3.3 70B) to generate a structured reel script."""

    system_prompt = """You are an expert social media content creator specializing in short-form video reels.
Generate engaging, viral-worthy scripts for Instagram/TikTok reels.

You MUST return ONLY valid JSON (no markdown, no code fences) with this exact structure:
{
    "title": "Catchy reel title",
    "scenes": [
        {
            "scene_number": 1,
            "narration": "What the voiceover says for this scene (1-2 sentences, punchy and engaging)",
            "image_prompt": "SHORT image description, max 12 words, simple English, no special characters or quotes",
            "text_overlay": "Short text shown on screen (optional, 3-6 words max)"
        }
    ],
    "hashtags": ["relevant", "hashtags", "for", "the", "reel"]
}

CRITICAL RULES FOR image_prompt:
- MAXIMUM 12 words per image prompt
- Use ONLY simple English words, commas, and spaces
- NO apostrophes, quotes, colons, semicolons, or special characters
- NO URLs or technical terms
- Example good prompt: "aerial view of Tokyo neon cityscape at night, cinematic"
- Example bad prompt: "A cinematic aerial view of Tokyo's neon-lit cityscape at night, with a focus on the Shibuya Crossing"

Other guidelines:
- Keep narration concise and engaging (social media style)
- Text overlays should be punchy, large-text-friendly phrases
- Include 5-8 relevant hashtags
- Start with a hook in scene 1
- End with a call-to-action or powerful closing
- Return ONLY the JSON object, nothing else"""

    user_prompt = f"""Create a {num_scenes}-scene reel script about: "{prompt}"

Visual style: {style}
Make it engaging, informative, and suitable for Instagram Reels / TikTok.
Each image prompt should specify the "{style}" visual style.
Return ONLY valid JSON."""

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.8,
        "max_tokens": 2000,
        "response_format": {"type": "json_object"}
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(
            GROQ_API_URL,
            json=payload,
            headers=headers,
            timeout=30.0
        )
        response.raise_for_status()
        data = response.json()

    raw_text = data["choices"][0]["message"]["content"]

    # Clean up response if it contains markdown code fences
    raw_text = raw_text.strip()
    if raw_text.startswith("```"):
        raw_text = raw_text.split("\n", 1)[1]
        if raw_text.endswith("```"):
            raw_text = raw_text[:-3]
        raw_text = raw_text.strip()

    raw = json.loads(raw_text)

    scenes = [
        SceneScript(
            scene_number=s["scene_number"],
            narration=s["narration"],
            image_prompt=s["image_prompt"],
            text_overlay=s.get("text_overlay")
        )
        for s in raw["scenes"]
    ]

    return ReelScript(
        title=raw["title"],
        scenes=scenes,
        hashtags=raw.get("hashtags", [])
    )
