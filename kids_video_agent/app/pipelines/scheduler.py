from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import structlog

from app.core.config import Settings

logger = structlog.get_logger()


class PipelineScheduler:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.scheduler = AsyncIOScheduler(timezone=settings.scheduler_timezone)

    def register_daily_job(self, coro_factory) -> None:
        trigger = CronTrigger(hour=self.settings.daily_cron_hour_utc, minute=0)
        self.scheduler.add_job(coro_factory, trigger=trigger, id="daily_video_job", replace_existing=True)
        logger.info("scheduler_job_registered", hour_utc=self.settings.daily_cron_hour_utc)

    def start(self) -> None:
        self.scheduler.start()
        logger.info("scheduler_started")

    def shutdown(self) -> None:
        self.scheduler.shutdown(wait=False)
        logger.info("scheduler_stopped")
