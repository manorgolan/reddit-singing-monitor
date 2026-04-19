from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from db import get_db
from scheduler import scanner_state, trigger_manual_scan
from config_loader import load_config

router = APIRouter(prefix="/api", tags=["scanner"])


@router.post("/scan")
def scan_now(db: Session = Depends(get_db)):
    """Trigger an immediate Reddit scan. Returns immediately; scan runs in background."""
    if scanner_state["is_scanning"]:
        return {"message": "Scan already in progress"}
    config = load_config()
    trigger_manual_scan(config, get_db)
    return {"message": "Scan started"}


@router.get("/status")
def get_status():
    """Return current scan state."""
    return {
        "is_scanning": scanner_state["is_scanning"],
        "last_scanned_at": (
            scanner_state["last_scanned_at"].isoformat()
            if scanner_state["last_scanned_at"] else None
        ),
    }
