from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import Settings
from app.services.llm_service import LLMService
from app.services.content_service import ContentService
from app.services.media_service import MediaService
from app.services.video_assembly_service import VideoAssemblyService
from app.services.youtube_service import YouTubeService
from app.orchestration.daily_pipeline import DailyVideoPipeline


def build_pipeline(settings: Settings, session: AsyncSession) -> DailyVideoPipeline:
    llm = LLMService(settings)
    content = ContentService(llm)
    media = MediaService(settings)
    assembly = VideoAssemblyService(settings)
    youtube = YouTubeService()
    return DailyVideoPipeline(session, content, media, assembly, youtube)
