import asyncio
from datetime import datetime


class YouTubeService:
    async def upload_video(
        self,
        video_path: str,
        title: str,
        description: str,
        tags: list[str],
        thumbnail_path: str,
    ) -> str:
        # Replace with google-api-python-client resumable upload.
        _ = (video_path, title, description, tags, thumbnail_path)
        await asyncio.sleep(0)
        return f"stub_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
