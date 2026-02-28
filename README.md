# AI Reel Generator

A full-stack application that generates social media reels (Instagram/TikTok) using AI. Provide a topic and the app automatically creates a complete reel with AI-generated script, visuals, voiceover, and video — **100% free, no credit card required**.

---

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Architecture / Pipeline](#architecture--pipeline)
- [Prerequisites](#prerequisites)
- [Setup](#setup)
  - [Quick Start (Windows)](#quick-start-windows)
  - [Manual Setup](#manual-setup)
- [Usage](#usage)
- [API Reference](#api-reference)
- [Project Structure](#project-structure)
- [Configuration & Customization](#configuration--customization)
- [Cost](#cost)
- [Troubleshooting](#troubleshooting)

---

## Features

- **AI Script Writing** — Generates engaging, scene-by-scene scripts with narration, image prompts, text overlays, and hashtags.
- **AI Image Generation** — Creates visuals for every scene using Pollinations.ai (FLUX model). Falls back to gradient placeholders on failure.
- **AI Voiceover** — Produces natural-sounding narration via Microsoft Edge-TTS with multiple voice/accent options.
- **Automated Video Composition** — Stitches images, audio, and text overlays into a single MP4 using MoviePy + FFmpeg.
- **Real-Time Progress Tracking** — Frontend polls the backend and shows a step-by-step progress bar.
- **Phone Mockup Preview** — Preview the reel inside a phone frame; download the MP4 when done.
- **Multiple Aspect Ratios** — 9:16 (Reels/TikTok), 16:9 (Landscape), 1:1 (Square).
- **8 Visual Styles** — Cinematic, Anime, Photorealistic, Digital Art, Watercolor, 3D Render, Minimalist, Retro.
- **6 Voice Options** — US, UK, and Australian English voices (male & female).

---

## Tech Stack

| Layer | Technology | Cost |
|-------|-----------|------|
| **Frontend** | Next.js 14 · React 18 · TypeScript · Tailwind CSS | Free |
| **Backend** | Python · FastAPI · Uvicorn | Free |
| **Script AI** | Groq (Llama 3.3 70B) | Free (API key, no credit card) |
| **Image AI** | Pollinations.ai (FLUX) | Free (no API key needed) |
| **Voice AI** | Edge-TTS (Microsoft Neural Voices) | Free (no API key needed) |
| **Video** | MoviePy · Pillow · FFmpeg | Free |

---

## Architecture / Pipeline

```
┌─────────────┐     POST /api/generate      ┌───────────────────────────────────────────────┐
│   Next.js   │ ──────────────────────────►  │              FastAPI Backend                   │
│   Frontend  │                              │                                               │
│  (React 18) │  ◄── GET /api/status/{id} ── │  1. Groq / Llama 3.3  →  Script (JSON)        │
│             │       (polling every 2s)     │  2. Pollinations.ai   →  Scene Images (PNG)    │
│             │                              │  3. Edge-TTS          →  Voiceover Clips (MP3) │
│             │  ◄── GET /videos/{id}.mp4 ── │  4. MoviePy + FFmpeg  →  Final Reel (MP4)      │
└─────────────┘                              └───────────────────────────────────────────────┘
```

```
User Prompt → Groq/Llama 3.3 Script → Pollinations.ai Images → Edge-TTS Voice → MoviePy Compose → MP4 Reel
```

---

## Prerequisites

| Requirement | Version | Notes |
|-------------|---------|-------|
| **Python** | 3.11+ | 3.12 recommended |
| **Node.js** | 18+ | — |
| **FFmpeg** | Any recent | Must be on `PATH` — [download](https://ffmpeg.org/download.html) |
| **Groq API Key** | — | Free, no credit card — [get one here](https://console.groq.com/keys) |

---

## Setup

### Quick Start (Windows)

The project includes convenience scripts:

```bash
# Start both servers (installs dependencies automatically)
start.bat

# Stop both servers (kills processes on ports 3000 & 8000)
stop.bat
```

`start.bat` will:
1. Create a Python virtual environment (using Python 3.12).
2. Install backend dependencies.
3. Copy `.env.example` → `.env` if it doesn't exist (prompts you to add your Groq key).
4. Launch the FastAPI backend on **port 8000**.
5. Install frontend dependencies via `npm install`.
6. Launch the Next.js dev server on **port 3000**.

### Manual Setup

#### 1. Backend

```bash
cd backend

# Create & activate virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env       # Windows
# cp .env.example .env       # macOS / Linux
```

Edit `backend/.env` and add your Groq API key:

```env
GROQ_API_KEY=gsk_your-free-key-here
```

> **Note:** Only Groq requires an API key. Images (Pollinations.ai) and voice (Edge-TTS) are completely free with no keys.

Start the backend:

```bash
uvicorn main:app --reload --port 8000
```

#### 2. Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

#### 3. Open the App

Navigate to **http://localhost:3000** in your browser.

---

## Usage

1. **Enter a topic** — e.g. *"5 mind-blowing facts about the ocean"*.
2. **Choose settings** — visual style, aspect ratio, number of scenes (2–10), duration per scene.
3. **Toggle voiceover** — pick a voice and accent.
4. **Click Generate Reel** — watch real-time progress as each pipeline step completes.
5. **Preview** — the finished reel plays inside a phone mockup.
6. **Download** — click the download button to save the MP4.

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/generate` | Start a new reel generation job |
| `GET` | `/api/status/{job_id}` | Poll generation progress |
| `GET` | `/api/download/{job_id}` | Download the finished MP4 |
| `GET` | `/api/voices` | List available Edge-TTS voices |
| `GET` | `/api/health` | Health check |

Interactive docs available at **http://localhost:8000/docs** (Swagger UI).

### Example Request

```json
POST /api/generate
{
  "prompt": "5 mind-blowing facts about the ocean",
  "num_scenes": 5,
  "duration_per_scene": 3.0,
  "aspect_ratio": "9:16",
  "add_voiceover": true,
  "style": "cinematic",
  "voice": "en-US-ChristopherNeural"
}
```

### Example Response

```json
{
  "job_id": "a1b2c3d4",
  "status": "pending",
  "progress": 0,
  "message": "Job queued...",
  "video_url": null,
  "script": null
}
```

### Generation Statuses

| Status | Progress | Description |
|--------|----------|-------------|
| `pending` | 0% | Job is queued |
| `generating_script` | 10–20% | Groq/Llama writing the script |
| `generating_images` | 30–60% | Pollinations.ai creating visuals |
| `generating_voice` | 70–85% | Edge-TTS producing voiceover |
| `composing_video` | 90% | MoviePy stitching the reel |
| `completed` | 100% | MP4 ready for download |
| `failed` | 0% | Error occurred |

---

## Project Structure

```
demo/
├── start.bat                        # One-click launch (Windows)
├── stop.bat                         # Kill both servers (Windows)
├── README.md
│
├── backend/
│   ├── main.py                      # FastAPI server, routes & job orchestration
│   ├── models.py                    # Pydantic request/response models
│   ├── config.py                    # Environment variables & directory setup
│   ├── requirements.txt             # Python dependencies
│   ├── .env.example                 # Template for environment variables
│   ├── output/                      # Generated MP4 reels
│   ├── temp/                        # Intermediate images & audio (auto-cleaned)
│   └── services/
│       ├── script_generator.py      # Groq / Llama 3.3 70B script generation
│       ├── image_generator.py       # Pollinations.ai image generation + fallback
│       ├── voice_generator.py       # Edge-TTS voiceover generation
│       └── video_composer.py        # MoviePy + Pillow video composition
│
└── frontend/
    ├── next.config.js               # API proxy rewrites → localhost:8000
    ├── tailwind.config.js           # Tailwind theme & custom animations
    ├── package.json
    └── src/
        ├── app/
        │   ├── page.tsx             # Main page (job state, polling, layout)
        │   ├── layout.tsx           # Root layout (Inter font, metadata)
        │   └── globals.css          # Global styles, glass morphism, phone frame
        └── components/
            ├── ReelForm.tsx          # Generation form (prompt, style, voice, etc.)
            ├── ProgressTracker.tsx   # Step-by-step progress with live status
            ├── ReelPreview.tsx       # Phone mockup video player + download
            └── ScriptPreview.tsx     # Expandable script/scene viewer
```

---

## Configuration & Customization

### Voices

The app ships with 6 preset voices. All available Edge-TTS English voices can be fetched via `GET /api/voices`. To change the default, edit `DEFAULT_VOICE` in `backend/services/voice_generator.py`.

| Voice ID | Name | Gender | Accent |
|----------|------|--------|--------|
| `en-US-ChristopherNeural` | Christopher | Male | US |
| `en-US-JennyNeural` | Jenny | Female | US |
| `en-GB-RyanNeural` | Ryan | Male | UK |
| `en-GB-SoniaNeural` | Sonia | Female | UK |
| `en-AU-WilliamNeural` | William | Male | AU |
| `en-AU-NatashaNeural` | Natasha | Female | AU |

### Visual Styles

Cinematic · Anime · Photorealistic · Digital Art · Watercolor · 3D Render · Minimalist · Retro Vintage

### LLM Model

The default model is `llama-3.3-70b-versatile` via Groq. To switch models (e.g. `llama-3.1-8b-instant` for faster generation), edit `backend/services/script_generator.py`.

### Extending the Video

- **Transitions** — Add MoviePy transitions (fade, slide, zoom) in `video_composer.py`.
- **Background Music** — Composite an audio track in the `compose_reel()` function.
- **Watermarks / Branding** — Use Pillow to overlay logos in `create_text_overlay_image()`.

---

## Cost

| Service | Cost |
|---------|------|
| Groq (script generation) | **$0.00** — free tier |
| Pollinations.ai (image generation) | **$0.00** — free, no key |
| Edge-TTS (voiceover) | **$0.00** — free, no key |
| **Total per reel** | **$0.00** |

> Groq's free tier allows ~14,400 requests/day with Llama 3.3 70B.

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `FFmpeg not found` | Install FFmpeg and ensure it's on your system `PATH`. |
| `Groq 401 Unauthorized` | Check that `GROQ_API_KEY` is set correctly in `backend/.env`. |
| Images fail / use placeholders | Pollinations.ai may be rate-limited. The app auto-generates gradient placeholders as a fallback. |
| Port already in use | Run `stop.bat` or manually kill processes on ports 3000 / 8000. |
| `MoviePy ANTIALIAS error` | Already patched — `video_composer.py` maps `Image.ANTIALIAS` → `Image.LANCZOS` for Pillow 10+. |
| Slow generation | Image generation is the bottleneck (network calls). Reducing `num_scenes` speeds things up. |
