# Kids Video Agent (Autonomous Daily YouTube Pipeline)

Production-style FastAPI + async orchestration system that generates, assembles, and uploads one kids-safe educational video every day.

## What this project does

- Picks one **trending, age-appropriate topic** daily (ages 6–12).
- Generates a **600–900 word script** with:
  - hook in first 10 seconds
  - storytelling + humor
  - 3 curiosity triggers
  - strong CTA
- Builds **8–15 scene storyboard** with visual/animation/voice instructions.
- Generates media assets (video model if available; fallback = images + motion pipeline).
- Creates child-friendly voiceover + playful background music.
- Assembles 1080p MP4 with subtitles, animated captions, and fun SFX hooks.
- Generates thumbnail + SEO package (title, description, 20 tags, 5 hashtags).
- Uploads to YouTube API and stores metadata/history in database.

## Architecture

```text
kids_video_agent/
├── app/
│   ├── api/                       # reserved for additional REST endpoints
│   ├── core/                      # config + logging
│   ├── db/                        # SQLAlchemy models/session/repository
│   ├── models/                    # Pydantic DTOs
│   ├── orchestration/             # pipeline + dependency factory
│   ├── pipelines/                 # scheduler module
│   ├── services/                  # provider adapters (LLM/media/youtube)
│   ├── utils/                     # guardrails (safety)
│   └── main.py                    # FastAPI service entrypoint
├── scripts/
│   └── run_daily.py               # one-shot pipeline execution
├── tests/
├── .env.example
└── pyproject.toml
```

## Core flow

1. `ContentService.generate_topic()` proposes a safe trending topic while excluding history.
2. `generate_script()` enforces 3–5 min narrative script constraints.
3. `generate_scenes()` creates per-scene visual + animation + voice direction.
4. `MediaService` creates visual assets, voiceover, music, and thumbnail artifacts.
5. `VideoAssemblyService` renders `final_video.mp4` (replace placeholder with ffmpeg/remotion).
6. `YouTubeService` uploads video and thumbnail (replace stub with Google API integration).
7. `VideoJobRepository` persists full metadata, avoiding topic repetition.

## Safety controls

- Hard-filter banned sensitive keywords.
- Prompt-level constraints: no violence, no politics, no misinformation.
- Structured JSON validation through Pydantic.
- Topic history check to prevent repeats.

## Run locally

```bash
cd kids_video_agent
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
cp .env.example .env
uvicorn app.main:app --reload
```

Manual one-shot run:

```bash
python scripts/run_daily.py
```

## FastAPI endpoints

- `GET /health` → service status.
- `POST /run-once` → execute pipeline immediately.

## Daily automation

- APScheduler runs every day at `DAILY_CRON_HOUR_UTC`.
- For production deployment, run service continuously (Docker, VM, or Kubernetes).
- Horizontal scaling strategy:
  - Use one scheduler leader (or external scheduler like Cloud Scheduler/CronJob).
  - Move job queue to Redis/Celery/Arq for parallel rendering.
  - Store assets in object storage (S3/GCS) and metadata in Postgres.

## Production hardening checklist

- Replace stubs with real model providers:
  - LLM: OpenAI/Anthropic/Vertex
  - Image/video: Runway/Pika/Luma/Fal
  - TTS: ElevenLabs/Azure TTS
  - Music: Suno/Udio/licensed library
- Add YouTube OAuth2 refresh flow and resumable upload.
- Add fact-check retrieval layer for science/history claims.
- Add moderation endpoints + human fallback review for uncertain outputs.
- Add observability: OpenTelemetry traces, Sentry alerts, metrics dashboard.
- Add retries + dead-letter queue for failed jobs.

## Example deployment (Docker)

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -e .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Deploy behind a process manager, mount persistent storage for artifacts, and set secrets via environment variables.
