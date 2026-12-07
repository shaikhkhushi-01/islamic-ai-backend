"""Admin-only, read-only SQLite snapshot export for pre-migration backups."""
import os
import sqlite3
import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask

from auth import require_admin
from database import DB_PATH

router = APIRouter()


def _remove_file(path: str) -> None:
    try:
        os.remove(path)
    except FileNotFoundError:
        pass


@router.get("/admin/backup/sqlite")
def download_sqlite_backup(current_user=Depends(require_admin)):
    """Download a consistent SQLite snapshot; never mutates the live database."""
    if os.getenv("DATABASE_URL", "").strip():
        raise HTTPException(
            status_code=409,
            detail="SQLite export is unavailable while DATABASE_URL selects PostgreSQL.",
        )

    source_path = Path(DB_PATH)
    if not source_path.is_file():
        raise HTTPException(status_code=404, detail="SQLite database file was not found.")

    temp = tempfile.NamedTemporaryFile(prefix="islamic-ai-backup-", suffix=".sqlite", delete=False)
    backup_path = temp.name
    temp.close()

    try:
        # SQLite's backup API produces a consistent snapshot while the app is in use.
        with sqlite3.connect(f"file:{source_path}?mode=ro", uri=True, timeout=15) as source:
            with sqlite3.connect(backup_path) as destination:
                source.backup(destination)
                integrity = destination.execute("PRAGMA integrity_check").fetchone()
                if not integrity or integrity[0] != "ok":
                    raise RuntimeError("SQLite backup integrity check failed.")
                # Ensure the expected application tables are present in the snapshot.
                tables = {
                    row[0]
                    for row in destination.execute(
                        "SELECT name FROM sqlite_master WHERE type='table'"
                    ).fetchall()
                }
                required = {"users", "chat_history", "feedback", "knowledge", "chat_memory"}
                if not required.issubset(tables):
                    raise RuntimeError("Backup is missing one or more expected application tables.")
    except Exception as exc:
        _remove_file(backup_path)
        if isinstance(exc, RuntimeError):
            raise HTTPException(status_code=500, detail=str(exc)) from exc
        raise HTTPException(status_code=500, detail="Could not create a verified SQLite snapshot.") from exc

    return FileResponse(
        backup_path,
        media_type="application/vnd.sqlite3",
        filename="islamic-ai-backup.sqlite",
        headers={"X-Backup-Integrity": "ok"},
        background=BackgroundTask(_remove_file, backup_path),
    )
