from __future__ import annotations

import time

from stock_bot.engine import run_cycle


def run_daily(interval_seconds: int = 60 * 30) -> None:
    """Simple loop to scan repeatedly during market hours.

    In production, replace this with cron/Airflow/Celery and proper market-hours checks.
    """
    while True:
        executions = run_cycle()
        print(f"Cycle done. Executions: {len(executions)}")
        time.sleep(interval_seconds)


if __name__ == "__main__":
    run_daily()
