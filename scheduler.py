import logging
import threading
from datetime import datetime, timezone

from apscheduler.schedulers.background import BackgroundScheduler

from config_loader import AppConfig

logger = logging.getLogger(__name__)

# Global state — read by the /api/status endpoint
scanner_state: dict = {
    "is_scanning": False,
    "last_scanned_at": None,  # datetime | None
}


def _now() -> datetime:
    """Return current UTC time as a timezone-naive datetime."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _open_db(db_factory):
    gen = db_factory()
    db = next(gen)
    return db, gen


def _close_db(gen):
    try:
        next(gen)
    except StopIteration:
        pass


def _do_scan(config: AppConfig, db_factory, trigger: str = "scheduled"):
    """Run a scan job (called by scheduler and manual trigger)."""
    if scanner_state["is_scanning"]:
        return  # Avoid concurrent scans

    from scanner import run_scan  # Deferred to avoid circular import

    scanner_state["is_scanning"] = True
    gen = None
    try:
        db, gen = _open_db(db_factory)
        run_scan(config, db, trigger=trigger)
        scanner_state["last_scanned_at"] = _now()
    except Exception:
        logger.exception("Scan failed")
    finally:
        if gen is not None:
            _close_db(gen)
        scanner_state["is_scanning"] = False


def setup_scheduler(config: AppConfig, db_factory) -> BackgroundScheduler:
    """Initialize and start the APScheduler for daily scans."""
    scheduler = BackgroundScheduler(timezone="UTC")

    parts = config.scan.scan_time.split(":")
    if len(parts) != 2:
        raise ValueError(
            f"Invalid scan_time format: {config.scan.scan_time!r}. Expected 'HH:MM'."
        )
    try:
        hour, minute = int(parts[0]), int(parts[1])
    except ValueError:
        raise ValueError(
            f"Invalid scan_time format: {config.scan.scan_time!r}. Expected 'HH:MM'."
        )
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError(f"scan_time out of range: {config.scan.scan_time!r}")

    scheduler.add_job(
        _do_scan,
        trigger="cron",
        hour=hour,
        minute=minute,
        args=[config, db_factory],
        id="daily_scan",
    )

    scheduler.start()
    return scheduler


def trigger_manual_scan(config: AppConfig, db_factory) -> None:
    """Trigger a Reddit scan immediately in a background daemon thread."""
    thread = threading.Thread(
        target=_do_scan, args=[config, db_factory, "manual"], daemon=True
    )
    thread.start()
