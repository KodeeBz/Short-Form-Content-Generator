from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class AspectRatio(str, Enum):
    PORTRAIT = "9:16"   # Instagram/TikTok Reels
    LANDSCAPE = "16:9"  # YouTube Shorts landscape
    SQUARE = "1:1"      # Square format


class ReelRequest(BaseModel):
    prompt: str = Field(..., description="Topic or idea for the reel", min_length=3, max_length=500)
    num_scenes: int = Field(default=5, ge=2, le=10, description="Number of scenes/slides")
    duration_per_scene: float = Field(default=3.0, ge=1.5, le=8.0, description="Duration per scene in seconds")
    aspect_ratio: AspectRatio = Field(default=AspectRatio.PORTRAIT)
    add_voiceover: bool = Field(default=True, description="Generate AI voiceover narration")
    style: str = Field(default="cinematic", description="Visual style for image generation")
    voice: str = Field(default="en-US-ChristopherNeural", description="Edge-TTS voice ID")


class SceneScript(BaseModel):
    scene_number: int
    narration: str
    image_prompt: str
    text_overlay: Optional[str] = None


class ReelScript(BaseModel):
    title: str
    scenes: list[SceneScript]
    hashtags: list[str]


class ReelStatus(BaseModel):
    job_id: str
    status: str  # "pending", "generating_script", "generating_images", "generating_voice", "composing_video", "completed", "failed"
    progress: int = 0  # 0-100
    message: str = ""
    video_url: Optional[str] = None
    script: Optional[ReelScript] = None
