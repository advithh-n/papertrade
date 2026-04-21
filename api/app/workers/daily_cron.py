import asyncio
import structlog
from datetime import datetime
from app.infrastructure.persistence.database import async_session
from app.application.services.challenge_generator import generate_daily_challenges

log = structlog.get_logger()


async def daily_cron_loop():
    while True:
        now = datetime.utcnow()
        # Run at midnight UTC
        next_midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
        if now >= next_midnight:
            from datetime import timedelta
            next_midnight += timedelta(days=1)
        wait_seconds = (next_midnight - now).total_seconds()

        log.info("daily_cron_waiting", next_run=next_midnight.isoformat(), wait_seconds=wait_seconds)
        await asyncio.sleep(wait_seconds)

        try:
            async with async_session() as db:
                challenges = await generate_daily_challenges(db)
                log.info("daily_challenges_generated", count=len(challenges))
        except Exception as e:
            log.error("daily_cron_error", error=str(e))
