from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Kids Daily Video Agent"
    environment: str = "dev"
    log_level: str = "INFO"

    database_url: str = "sqlite+aiosqlite:///./kids_video_agent.db"
    scheduler_timezone: str = "UTC"
    daily_cron_hour_utc: int = 9

    llm_provider: str = "openai"
    llm_model: str = "gpt-4o-mini"
    llm_api_key: str | None = None

    image_provider: str = "fal"
    image_api_key: str | None = None
    video_provider: str = "runway"
    video_api_key: str | None = None
    tts_provider: str = "elevenlabs"
    tts_api_key: str | None = None
    music_provider: str = "suno"
    music_api_key: str | None = None

    youtube_client_id: str | None = None
    youtube_client_secret: str | None = None
    youtube_refresh_token: str | None = None
    youtube_channel_id: str | None = None

    assets_dir: str = "./generated_assets"
    render_fps: int = 30
    render_resolution: str = "1920x1080"

    max_script_words: int = Field(default=900, ge=600, le=1200)


@lru_cache
def get_settings() -> Settings:
    return Settings()
