import os
import re
import asyncio
import httpx
import urllib.parse
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from io import BytesIO
from config import TEMP_DIR

# Pollinations.ai - completely free, no API key needed
POLLINATIONS_URL = "https://image.pollinations.ai/prompt"


def _sanitize_prompt(prompt: str, max_length: int = 150) -> str:
    """Clean and shorten a prompt so the URL doesn't get too long (causes 530 errors)."""
    # Remove special chars that break URLs even after encoding
    cleaned = re.sub(r"[^\w\s,\-]", "", prompt)
    # Collapse whitespace
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    # Truncate to max length
    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length].rsplit(" ", 1)[0]
    return cleaned


def _is_valid_image(data: bytes) -> bool:
    """Check if the downloaded bytes are actually a valid image."""
    try:
        img = Image.open(BytesIO(data))
        img.verify()
        return True
    except Exception:
        return False


def _create_gradient_placeholder(width: int, height: int, prompt: str, scene_number: int) -> Image.Image:
    """Create a nice gradient placeholder image with text when AI generation fails."""
    # Generate a color palette based on scene number
    palettes = [
        [(30, 0, 60), (100, 20, 120)],     # purple
        [(0, 30, 60), (0, 80, 130)],        # blue
        [(10, 40, 30), (20, 100, 70)],      # green
        [(60, 20, 0), (140, 60, 10)],       # orange
        [(50, 0, 30), (120, 10, 60)],       # magenta
        [(0, 30, 50), (0, 100, 100)],       # teal
    ]
    c1, c2 = palettes[scene_number % len(palettes)]

    img = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(img)

    # Vertical gradient
    for y in range(height):
        ratio = y / height
        r = int(c1[0] + (c2[0] - c1[0]) * ratio)
        g = int(c1[1] + (c2[1] - c1[1]) * ratio)
        b = int(c1[2] + (c2[2] - c1[2]) * ratio)
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    # Add some visual interest - circles
    for _ in range(8):
        cx = random.randint(0, width)
        cy = random.randint(0, height)
        radius = random.randint(50, 200)
        opacity_img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        opacity_draw = ImageDraw.Draw(opacity_img)
        opacity_draw.ellipse(
            [(cx - radius, cy - radius), (cx + radius, cy + radius)],
            fill=(255, 255, 255, 15)
        )
        img = Image.alpha_composite(img.convert("RGBA"), opacity_img).convert("RGB")

    # Apply slight blur for smoothness
    img = img.filter(ImageFilter.GaussianBlur(radius=3))

    return img


async def generate_image(
    prompt: str,
    scene_number: int,
    job_id: str,
    aspect_ratio: str = "9:16",
    max_retries: int = 3
) -> str:
    """Generate an image using Pollinations.ai (free, no API key) with retries and fallback."""

    # Map aspect ratios to pixel dimensions
    size_map = {
        "9:16": (720, 1280),
        "16:9": (1280, 720),
        "1:1": (1024, 1024)
    }
    width, height = size_map.get(aspect_ratio, (720, 1280))

    job_dir = os.path.join(TEMP_DIR, job_id)
    os.makedirs(job_dir, exist_ok=True)
    image_path = os.path.join(job_dir, f"scene_{scene_number}.png")

    # Sanitize the prompt — long/special-char prompts cause 530 errors
    short_prompt = _sanitize_prompt(prompt)
    encoded_prompt = urllib.parse.quote(short_prompt)

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
        "Accept": "image/*, */*",
    }

    last_error = None
    for attempt in range(max_retries):
        seed = random.randint(1, 999999)
        image_url = f"{POLLINATIONS_URL}/{encoded_prompt}?width={width}&height={height}&nologo=true&seed={seed}"

        try:
            print(f"  [Scene {scene_number}] Attempt {attempt + 1}/{max_retries} — URL length: {len(image_url)}")
            async with httpx.AsyncClient(follow_redirects=True) as http_client:
                img_response = await http_client.get(image_url, headers=headers, timeout=180.0)
                img_response.raise_for_status()

                content = img_response.content
                content_type = img_response.headers.get("content-type", "")

                # Validate it's actually an image
                if "text/html" in content_type or len(content) < 1000:
                    print(f"  [Scene {scene_number}] Got non-image response ({content_type}, {len(content)} bytes)")
                    last_error = f"Non-image response: {content_type}"
                    await asyncio.sleep(5 * (attempt + 1))
                    continue

                if not _is_valid_image(content):
                    print(f"  [Scene {scene_number}] Invalid image data, retrying...")
                    last_error = "Invalid image data"
                    await asyncio.sleep(5 * (attempt + 1))
                    continue

                with open(image_path, "wb") as f:
                    f.write(content)

                file_size = os.path.getsize(image_path)
                print(f"  [Scene {scene_number}] OK — saved {file_size:,} bytes")
                return image_path

        except httpx.TimeoutException:
            print(f"  [Scene {scene_number}] Timeout on attempt {attempt + 1}")
            last_error = "Timeout"
            await asyncio.sleep(8 * (attempt + 1))
        except Exception as e:
            print(f"  [Scene {scene_number}] Error: {e}")
            last_error = str(e)
            await asyncio.sleep(5 * (attempt + 1))

    # All retries failed — generate a styled placeholder so the video isn't just black
    print(f"  [Scene {scene_number}] All attempts failed, creating gradient placeholder")
    placeholder = _create_gradient_placeholder(width, height, prompt, scene_number)
    placeholder.save(image_path, "PNG")
    return image_path


async def generate_all_images(
    image_prompts: list[dict],
    job_id: str,
    aspect_ratio: str = "9:16"
) -> list[str]:
    """Generate all scene images sequentially for reliability."""

    paths = []
    for prompt_data in image_prompts:
        try:
            path = await generate_image(
                prompt=prompt_data["prompt"],
                scene_number=prompt_data["scene_number"],
                job_id=job_id,
                aspect_ratio=aspect_ratio
            )
            paths.append(path)
            # Delay between requests — Pollinations rate limits aggressively
            await asyncio.sleep(3)
        except Exception as e:
            print(f"  [Scene {prompt_data['scene_number']}] Fatal: {e}")
            paths.append(None)

    return paths
