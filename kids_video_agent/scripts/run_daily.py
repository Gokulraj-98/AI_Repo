import asyncio
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.models import Base
from app.db.session import engine, AsyncSessionLocal
from app.orchestration.factory import build_pipeline


async def main() -> None:
    settings = get_settings()
    configure_logging(settings.log_level)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as session:
        pipeline = build_pipeline(settings, session)
        result = await pipeline.run()
        print(result.model_dump())


if __name__ == "__main__":
    asyncio.run(main())
