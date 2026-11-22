"""Local-only backup of SQLite data, media, and migration history. No third-party libs."""
from datetime import datetime
from pathlib import Path
import sqlite3
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parents[1]
DATABASE = ROOT / "db.sqlite3"
DESTINATION = ROOT / "backups"


def main():
    """Create a timestamped ZIP without locking or copying an in-progress SQLite file."""
    if not DATABASE.is_file():
        raise SystemExit("No db.sqlite3 found in the portfolio folder. Initialize Django first.")
    DESTINATION.mkdir(exist_ok=True)
    archive = DESTINATION / f"asjad_portfolio_{datetime.now():%Y%m%d_%H%M%S}.zip"
    with tempfile.TemporaryDirectory() as tmp:
        temp_db = Path(tmp) / "db.sqlite3"
        with sqlite3.connect(str(DATABASE)) as source, sqlite3.connect(str(temp_db)) as target:
            source.backup(target)
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as out:
            out.write(temp_db, "db.sqlite3")
            for directory in [ROOT / "media", ROOT / "core" / "migrations"]:
                if directory.is_dir():
                    for file in directory.rglob("*"):
                        if file.is_file() and "__pycache__" not in file.parts and file.suffix != ".pyc":
                            out.write(file, file.relative_to(ROOT).as_posix())
    print("Created portfolio backup:", archive)
    print("Keep backup ZIP private: it may contain visitor messages and personal files.")


if __name__ == "__main__":
    main()
