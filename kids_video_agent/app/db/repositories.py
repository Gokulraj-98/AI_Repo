from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import VideoJob


class VideoJobRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def topic_exists(self, topic: str) -> bool:
        query = select(VideoJob.id).where(VideoJob.topic == topic)
        result = await self.session.execute(query)
        return result.scalar_one_or_none() is not None

    async def latest_topics(self, limit: int = 30) -> list[str]:
        query = select(VideoJob.topic).order_by(VideoJob.created_at.desc()).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def create(self, payload: dict) -> VideoJob:
        job = VideoJob(**payload)
        self.session.add(job)
        await self.session.commit()
        await self.session.refresh(job)
        return job

    async def update_status(self, job: VideoJob, status: str, error: str | None = None) -> VideoJob:
        job.status = status
        job.error_message = error
        await self.session.commit()
        await self.session.refresh(job)
        return job
