import os
from PIL import Image, ImageDraw, ImageFont

# Fix: Pillow 10+ removed ANTIALIAS, MoviePy still references it
if not hasattr(Image, "ANTIALIAS"):
    Image.ANTIALIAS = Image.LANCZOS

from moviepy.editor import (
    ImageClip, AudioFileClip, TextClip, CompositeVideoClip,
    concatenate_videoclips, ColorClip
)
from config import OUTPUT_DIR, TEMP_DIR


def get_resolution(aspect_ratio: str) -> tuple:
    """Get video resolution from aspect ratio."""
    resolutions = {
        "9:16": (1080, 1920),
        "16:9": (1920, 1080),
        "1:1": (1080, 1080)
    }
    return resolutions.get(aspect_ratio, (1080, 1920))


def create_text_overlay_image(
    text: str,
    size: tuple,
    font_size: int = 60,
    padding: int = 40
) -> str:
    """Create a transparent PNG with text overlay using Pillow (avoids ImageMagick dependency)."""
    import tempfile

    width, height = size
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Try to use a nice font, fall back to default
    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except (OSError, IOError):
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", font_size)
        except (OSError, IOError):
            font = ImageFont.load_default()

    # Word wrap text
    words = text.split()
    lines = []
    current_line = ""
    max_width = width - (padding * 2)

    for word in words:
        test_line = f"{current_line} {word}".strip()
        bbox = draw.textbbox((0, 0), test_line, font=font)
        if bbox[2] - bbox[0] <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word
    if current_line:
        lines.append(current_line)

    # Calculate total text height
    line_height = font_size + 10
    total_height = len(lines) * line_height

    # Draw semi-transparent background bar
    bg_y_start = height - total_height - (padding * 3)
    bg_y_end = height - padding
    draw.rectangle(
        [(0, bg_y_start), (width, bg_y_end)],
        fill=(0, 0, 0, 160)
    )

    # Draw text
    y = bg_y_start + padding
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        text_width = bbox[2] - bbox[0]
        x = (width - text_width) // 2
        # Draw shadow
        draw.text((x + 2, y + 2), line, fill=(0, 0, 0, 200), font=font)
        # Draw text
        draw.text((x, y), line, fill=(255, 255, 255, 255), font=font)
        y += line_height

    temp_path = tempfile.mktemp(suffix=".png")
    img.save(temp_path)
    return temp_path


def compose_scene(
    image_path: str,
    audio_path: str | None,
    text_overlay: str | None,
    duration: float,
    resolution: tuple
) -> CompositeVideoClip:
    """Compose a single scene with image, optional text overlay, and optional audio."""

    width, height = resolution
    audio_clip = None

    # Create image clip
    if image_path and os.path.exists(image_path) and os.path.getsize(image_path) > 0:
        print(f"    Using image: {image_path} ({os.path.getsize(image_path)} bytes)")
        img_clip = ImageClip(image_path).resize(newsize=(width, height))
    else:
        print(f"    WARNING: Missing image at {image_path}, using fallback color")
        img_clip = ColorClip(size=(width, height), color=(30, 30, 40))

    # If audio exists, use its duration; otherwise use specified duration
    if audio_path and os.path.exists(audio_path) and os.path.getsize(audio_path) > 0:
        print(f"    Using audio: {audio_path} ({os.path.getsize(audio_path)} bytes)")
        audio_clip = AudioFileClip(audio_path)
        scene_duration = max(audio_clip.duration + 0.5, duration)
        img_clip = img_clip.set_duration(scene_duration)
    else:
        print(f"    WARNING: Missing audio at {audio_path}, no voiceover for this scene")
        img_clip = img_clip.set_duration(duration)

    layers = [img_clip]

    # Add text overlay using Pillow-generated image (no ImageMagick needed)
    if text_overlay:
        overlay_path = create_text_overlay_image(text_overlay, (width, height))
        overlay_clip = (
            ImageClip(overlay_path, transparent=True)
            .set_duration(img_clip.duration)
            .set_position(("center", "center"))
        )
        layers.append(overlay_clip)

    # Build composite — then attach audio AFTER compositing
    composite = CompositeVideoClip(layers, size=(width, height))
    if audio_clip:
        composite = composite.set_audio(audio_clip)

    return composite


def compose_reel(
    job_id: str,
    image_paths: list[str],
    audio_paths: list[str | None],
    text_overlays: list[str | None],
    duration_per_scene: float,
    aspect_ratio: str = "9:16"
) -> str:
    """Compose the full reel video from all scenes."""

    resolution = get_resolution(aspect_ratio)
    scenes = []

    for i in range(len(image_paths)):
        scene = compose_scene(
            image_path=image_paths[i],
            audio_path=audio_paths[i] if audio_paths else None,
            text_overlay=text_overlays[i] if text_overlays else None,
            duration=duration_per_scene,
            resolution=resolution
        )
        scenes.append(scene)

    # Concatenate all scenes
    final_video = concatenate_videoclips(scenes, method="compose")

    # Check if any audio is present
    has_audio = any(
        (audio_paths[i] and os.path.exists(audio_paths[i]) and os.path.getsize(audio_paths[i]) > 0)
        for i in range(len(audio_paths))
        if audio_paths
    )
    print(f"  Final video has audio: {has_audio}")

    # Export
    output_path = os.path.join(OUTPUT_DIR, f"{job_id}.mp4")

    write_kwargs = {
        "fps": 30,
        "codec": "libx264",
        "preset": "medium",
        "threads": 4,
        "logger": "bar",
    }
    if has_audio:
        write_kwargs["audio_codec"] = "aac"
        write_kwargs["audio_bitrate"] = "192k"
    else:
        write_kwargs["audio"] = False

    final_video.write_videofile(output_path, **write_kwargs)

    # Clean up
    final_video.close()
    for scene in scenes:
        scene.close()

    return output_path


def cleanup_temp(job_id: str):
    """Remove temporary files for a completed job."""
    import shutil
    job_dir = os.path.join(TEMP_DIR, job_id)
    if os.path.exists(job_dir):
        shutil.rmtree(job_dir, ignore_errors=True)
