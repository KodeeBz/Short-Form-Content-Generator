import uuid
import asyncio
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from models import ReelRequest, ReelStatus, ReelScript
from services.script_generator import generate_script
from services.image_generator import generate_all_images
from services.voice_generator import generate_all_voiceovers
from services.video_composer import compose_reel, cleanup_temp
from config import OUTPUT_DIR

app = FastAPI(title="AI Reel Generator", version="1.0.0")

# CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve generated videos
app.mount("/videos", StaticFiles(directory=OUTPUT_DIR), name="videos")

# In-memory job tracking
jobs: dict[str, ReelStatus] = {}


def update_job(job_id: str, status: str, progress: int, message: str, **kwargs):
    """Update job status."""
    if job_id in jobs:
        jobs[job_id].status = status
        jobs[job_id].progress = progress
        jobs[job_id].message = message
        for key, value in kwargs.items():
            setattr(jobs[job_id], key, value)


async def process_reel(job_id: str, request: ReelRequest):
    """Background task: orchestrate the full reel generation pipeline."""
    try:
        # Step 1: Generate script
        update_job(job_id, "generating_script", 10, "AI is writing your script...")
        script = await generate_script(request.prompt, request.num_scenes, request.style)
        update_job(job_id, "generating_script", 20, "Script ready!", script=script)

        # Step 2: Generate images
        update_job(job_id, "generating_images", 30, "Generating visuals with Pollinations.ai...")
        image_prompts = [
            {"prompt": scene.image_prompt, "scene_number": scene.scene_number}
            for scene in script.scenes
        ]
        image_paths = await generate_all_images(image_prompts, job_id, request.aspect_ratio.value)
        success_count = len([p for p in image_paths if p])
        fail_count = len(image_paths) - success_count
        msg = f"Generated {success_count} images"
        if fail_count > 0:
            msg += f" ({fail_count} failed)"
        print(f"[{job_id}] Image generation: {msg}")
        update_job(job_id, "generating_images", 60, msg)

        # Step 3: Generate voiceovers (if enabled)
        audio_paths = [None] * len(script.scenes)
        if request.add_voiceover:
            update_job(job_id, "generating_voice", 70, "Creating AI voiceover...")
            narrations = [
                {"text": scene.narration, "scene_number": scene.scene_number}
                for scene in script.scenes
            ]
            audio_paths = await generate_all_voiceovers(narrations, job_id, request.voice)
            voice_ok = len([p for p in audio_paths if p])
            print(f"[{job_id}] Voice generation: {voice_ok}/{len(narrations)} clips OK")
            update_job(job_id, "generating_voice", 85, "Voiceover ready!")

        # Step 4: Compose video
        update_job(job_id, "composing_video", 90, "Stitching your reel together...")
        text_overlays = [scene.text_overlay for scene in script.scenes]

        # Run CPU-bound video composition in thread pool
        loop = asyncio.get_event_loop()
        video_path = await loop.run_in_executor(
            None,
            compose_reel,
            job_id,
            image_paths,
            audio_paths,
            text_overlays,
            request.duration_per_scene,
            request.aspect_ratio.value
        )

        video_url = f"/videos/{job_id}.mp4"
        update_job(job_id, "completed", 100, "Your reel is ready!", video_url=video_url)

        # Cleanup temp files
        cleanup_temp(job_id)

    except Exception as e:
        update_job(job_id, "failed", 0, f"Error: {str(e)}")
        print(f"Reel generation failed for {job_id}: {e}")
        import traceback
        traceback.print_exc()


@app.post("/api/generate", response_model=ReelStatus)
async def create_reel(request: ReelRequest, background_tasks: BackgroundTasks):
    """Start a new reel generation job."""
    job_id = str(uuid.uuid4())[:8]

    jobs[job_id] = ReelStatus(
        job_id=job_id,
        status="pending",
        progress=0,
        message="Job queued..."
    )

    background_tasks.add_task(process_reel, job_id, request)

    return jobs[job_id]


@app.get("/api/status/{job_id}", response_model=ReelStatus)
async def get_status(job_id: str):
    """Check the status of a reel generation job."""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    return jobs[job_id]


@app.get("/api/download/{job_id}")
async def download_reel(job_id: str):
    """Download the generated reel video."""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")

    job = jobs[job_id]
    if job.status != "completed":
        raise HTTPException(status_code=400, detail="Reel not ready yet")

    import os
    video_path = os.path.join(OUTPUT_DIR, f"{job_id}.mp4")
    if not os.path.exists(video_path):
        raise HTTPException(status_code=404, detail="Video file not found")

    return FileResponse(
        video_path,
        media_type="video/mp4",
        filename=f"reel_{job_id}.mp4"
    )


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "service": "AI Reel Generator"}


@app.get("/api/voices")
async def get_voices():
    """List available Edge-TTS voices."""
    from services.voice_generator import AVAILABLE_VOICES
    return {"voices": AVAILABLE_VOICES}
