from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.models import Base
from app.db.session import engine, AsyncSessionLocal
from app.orchestration.factory import build_pipeline
from app.pipelines.scheduler import PipelineScheduler

settings = get_settings()
configure_logging(settings.log_level)
scheduler = PipelineScheduler(settings)


async def run_daily_pipeline() -> None:
    async with AsyncSessionLocal() as session:
        pipeline = build_pipeline(settings, session)
        await pipeline.run()


@asynccontextmanager
async def lifespan(_: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    scheduler.register_daily_job(run_daily_pipeline)
    scheduler.start()
    yield
    scheduler.shutdown()


app = FastAPI(title=settings.app_name, lifespan=lifespan)


@app.get("/health")
async def healthcheck() -> dict:
    return {"status": "ok", "service": settings.app_name}


@app.post("/run-once")
async def run_once() -> dict:
    async with AsyncSessionLocal() as session:  # type: AsyncSession
        pipeline = build_pipeline(settings, session)
        result = await pipeline.run()
        return result.model_dump()
