"""Watch input_documents and process each newly copied invoice automatically."""
from __future__ import annotations

from pathlib import Path
import subprocess
import sys
import time

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_DIR = PROJECT_ROOT / "input_documents"
PROCESSOR = PROJECT_ROOT / "scripts" / "process_watched_invoice.py"
SUPPORTED = {".pdf", ".jpg", ".jpeg", ".png"}


class InvoiceHandler(FileSystemEventHandler):
    def __init__(self):
        self.last_processed: dict[Path, float] = {}

    def _process(self, candidate: str) -> None:
        file_path = Path(candidate)
        if file_path.suffix.lower() not in SUPPORTED or not file_path.exists():
            return
        now = time.monotonic()
        if now - self.last_processed.get(file_path, 0) < 10:
            return
        time.sleep(2)  # Give a copied file time to finish writing.
        self.last_processed[file_path] = now
        print(f"New invoice detected: {file_path.name}")
        completed = subprocess.run([sys.executable, str(PROCESSOR), str(file_path)], cwd=PROJECT_ROOT, text=True)
        if completed.returncode == 0:
            print(f"Processed: {file_path.name}")
        else:
            print(f"Processing failed: {file_path.name}")

    def on_created(self, event):
        if not event.is_directory:
            self._process(event.src_path)

    def on_moved(self, event):
        if not event.is_directory:
            self._process(event.dest_path)


if __name__ == "__main__":
    INPUT_DIR.mkdir(parents=True, exist_ok=True)
    observer = Observer()
    observer.schedule(InvoiceHandler(), str(INPUT_DIR), recursive=False)
    observer.start()
    print(f"Watching {INPUT_DIR}. Press Ctrl+C to stop.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
