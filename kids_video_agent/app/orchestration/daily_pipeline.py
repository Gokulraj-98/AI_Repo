from datetime import datetime
import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories import VideoJobRepository
from app.models.schemas import PipelineResult
from app.services.content_service import ContentService
from app.services.media_service import MediaService
from app.services.video_assembly_service import VideoAssemblyService
from app.services.youtube_service import YouTubeService
from app.utils.safety import assert_kid_safe

logger = structlog.get_logger()


class DailyVideoPipeline:
    def __init__(
        self,
        db_session: AsyncSession,
        content_service: ContentService,
        media_service: MediaService,
        video_assembly_service: VideoAssemblyService,
        youtube_service: YouTubeService,
    ):
        self.repo = VideoJobRepository(db_session)
        self.content = content_service
        self.media = media_service
        self.assembly = video_assembly_service
        self.youtube = youtube_service

    async def run(self) -> PipelineResult:
        run_id = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        recent_topics = await self.repo.latest_topics(limit=60)

        topic_candidate = await self.content.generate_topic(recent_topics)
        if await self.repo.topic_exists(topic_candidate.topic):
            raise RuntimeError("Generated duplicate topic. Retry with new candidate.")

        script_package = await self.content.generate_script(topic_candidate.topic)
        assert_kid_safe(script_package.script)

        scene_package = await self.content.generate_scenes(topic_candidate.topic, script_package.script)
        seo_package = await self.content.generate_seo(topic_candidate.topic, script_package.script)

        visual_paths = await self.media.generate_visual_assets(scene_package, run_id)
        voiceover_path = await self.media.generate_voiceover(script_package.script, run_id)
        music_path = await self.media.generate_music(run_id)
        thumbnail_path = await self.media.generate_thumbnail(topic_candidate.topic, run_id)

        video_path = await self.assembly.assemble(
            run_id,
            scene_package,
            visual_paths,
            voiceover_path,
            music_path,
        )

        youtube_video_id = await self.youtube.upload_video(
            video_path=video_path,
            title=seo_package.title,
            description=seo_package.description,
            tags=seo_package.tags,
            thumbnail_path=thumbnail_path,
        )

        await self.repo.create(
            {
                "topic": topic_candidate.topic,
                "topic_source": "llm",
                "script": script_package.script,
                "scenes": [scene.model_dump() for scene in scene_package.scenes],
                "title": seo_package.title,
                "description": seo_package.description,
                "tags": seo_package.tags,
                "hashtags": seo_package.hashtags,
                "thumbnail_path": thumbnail_path,
                "video_path": video_path,
                "youtube_video_id": youtube_video_id,
                "status": "uploaded",
            }
        )

        logger.info("pipeline_completed", topic=topic_candidate.topic, youtube_video_id=youtube_video_id)
        return PipelineResult(
            topic=topic_candidate.topic,
            video_path=video_path,
            thumbnail_path=thumbnail_path,
            youtube_video_id=youtube_video_id,
        )
