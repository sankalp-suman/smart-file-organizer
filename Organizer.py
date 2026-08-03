import os, shutil, hashlib, logging, argparse
from pathlib import Path
from datetime import datetime
from time import mktime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import time

logging.basicConfig(
    level=logging.INFO,
    handlers=[
        logging.FileHandler("organizer.log",encoding="utf-8"),
        logging.StreamHandler()
    ],
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

FOLDER_MAP = {
    ".jpg":"Images",".jpeg":"Images",".png":"Images",".gif":"Images",
    ".webp":"Images",".heic":"Images",".bmp":"Images",".svg":"Images",
    ".pdf":"Documents",".docx":"Documents",".xlsx":"Documents",
    ".pptx":"Documents",".txt":"Documents",".csv":"Documents",
    ".mp3":"Audio",".wav":"Audio",".flac":"Audio",".aac":"Audio",
    ".mp4":"Video",".mkv":"Video",".avi":"Video",".mov":"Video",
    ".py":"Code",".js":"Code",".html":"Code",".ipynb":"Code",
    ".zip":"Archives",".rar":"Archives",".gz":"Archives",
}

def safe_move(src, dest_folder):
    """Move src file to dest_folder, avoiding name collisions."""
    src = Path(src)
    dest_folder = Path(dest_folder)
    dest_folder.mkdir(parents=True, exist_ok=True)

    dest  = dest_folder / src.name
    counter = 1
    while dest.exists():
            dest = dest_folder / f"{src.stem}_{counter}{src.suffix}"
            counter += 1
    if counter > 1:
        logging.warning(f"Collision: {src.name} --> {dest.name}")

    shutil.move(str(src), str(dest))
    return dest

def organize_folder(source_dir, dest_base=None):
    """Sort all files in source_dir into sub-folders by type."""
    source_dir = Path(source_dir)
    dest_base = Path(dest_base) if dest_base else source_dir

    if not source_dir.exists():
        logging.error(f"Folder not found: {source_dir}")
        return

    logging.info(f"Starting organizer on: {source_dir}")

    moved = 0
    errors = 0
    skipped = 0

    for file in list(source_dir.iterdir()):
        if not file.is_file():
            skipped += 1
            continue

        ext = file.suffix.lower()
        category = FOLDER_MAP.get(ext, "Others")
        dest_folder = dest_base / category

        try:
            final_dest = safe_move(file, dest_folder)
            logging.info(f"Moved: {file.name} --> {category}/")
            moved += 1
        except Exception as e:
            logging.error(f"Failed to move {file.name}:{e}")
            errors += 1
    logging.info(f"Done -- {moved} moved, {skipped} folders skipped, {errors} errors")
    return moved, errors

def get_file_hash(filepath, chunk_size=8192):
    """Return MD5 hash of file contents."""
    hasher = hashlib.md5()
    with open(filepath, "rb") as f:
        while chunk := f.read(chunk_size):
            hasher.update(chunk)
    return hasher.hexdigest()

def handle_duplicates(source_dir):
    """Find duplicates files and move them to _duplicates/ sub-folder."""
    source_dir = Path(source_dir)
    dup_folder = source_dir / "_duplicates"

    seen_hashes = {}
    dups_found = 0

    for file in list(source_dir.rglob("*")):
        if not file.is_file(): continue
        if "_duplicates" in file.parts: continue

        try:
            h = get_file_hash(file)
        except Exception as e:
            logging.error(f"Could not hash {file.name}: {e}")
            continue

        if h in seen_hashes:
            original = seen_hashes[h]
            logging.info(f"Duplicate: {file.name} == {original.name}")
            dup_folder.mkdir(exist_ok=True)
            safe_move(file, dup_folder)
            dups_found += 1
        else:
            seen_hashes[h] = file

    logging.info(f"Duplicates: {dups_found} moved to _duplicates/")
    return dups_found

def rename_by_date(folder):
    """Prefix image/video files with their modification date."""
    folder = Path(folder)
    DATE_TYPES = {".jpg", ".jpeg", ".png", ".mp4", ".mov"}
    renamed = 0

    for file in list(folder.iterdir()):
        if not file.is_file(): continue
        if file.suffix.lower() not in DATE_TYPES: continue
        if file.stem[:10].replace("-", "").isdigit(): continue

        mtime = file.stat().st_mtime
        date_str = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d")
        new_name = file.parent / f"{date_str}_{file.name}"

        if not new_name.exists():
            file.rename(new_name)
            logging.info(f"Renamed: {file.name} --> {new_name.name}")
            renamed += 1

    logging.info(f"Renamed: {renamed} files with date prefix")
    return renamed

def create_test_folder():
    """Create dummy test files for safe development."""
    test_dir = Path("Test_downloads")
    test_dir.mkdir(exist_ok=True)

    files = [
        "report.pdf", "photo.jpg", "song.mp3",
        "script.py", "notes.docx", "data.csv",
        "video.mp4", "archive.zip", "unknown.xyz"
    ]

    for fname in files:
        f = test_dir / fname
        if not f.exists():
            f.write_text(f"dummy content for {fname}")

    dup = test_dir / "photo_copy.jpg"
    if not dup.exists():
        dup.write_text(f"dummy content for photo.jpg")

    logging.info(f"Test folder ready: {test_dir}")
    return test_dir

class DownloadHandler(FileSystemEventHandler):
    """Triggered whenever a file is created/modified in watched folder."""

    def __init__(self, watch_dir, dest_dir):
        self.watch_dir = Path(watch_dir)
        self.dest_dir = Path(dest_dir)

    def on_created(self, event):
        if event.is_directory:
            return
        file = Path(event.src_path)
        time.sleep(0.5)

        if not file.exists():
            return

        logging.info(f"New file detected: {file.name}")
        ext = file.suffix.lower()
        category = FOLDER_MAP.get(ext, "Others")
        dest_folder = self.dest_dir / category

        try:
            safe_move(file, dest_folder)
            logging.info(f"Auto-Moved: {file.name} --> {category}/")
        except Exception as e:
            logging.error(f"Auto-move failed: {e}")

def watch_folder(watch_dir, dest_dir=None):
    """Start watching a folder and auto-organize new files."""
    dest_dir = dest_dir or watch_dir
    handler  = DownloadHandler(watch_dir, dest_dir)
    observer = Observer()
    observer.schedule(handler, str(watch_dir), recursive=False)
    observer.start()
    logging.info(f"Watching folder: {watch_dir}. Press Ctrl+C to stop.")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        logging.info("Watcher stopped.")
    observer.join()

if __name__ == "__main__":
    test_dir = create_test_folder()
    print(f"\nTest files in {test_dir}:")
    for f in sorted(test_dir.iterdir()):
        print(f" {f.name}")