
import os
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from entropy_detector import calculate_file_entropy, ENTROPY_THRESHOLD
from app.database.db_manager import create_table, log_event

class RDRSFileHandler(FileSystemEventHandler):
    def __init__(self):
        super().__init__()
        self.last_modified = {}


    def on_created(self, event):
        if not event.is_directory:
            print("NEW FILE CREATED:", event.src_path)

            time.sleep(0.5)
            entropy = calculate_file_entropy(event.src_path)
            print("File Entropy:", round(entropy, 2))
            log_event(event.src_path, "CREATED", entropy)

            if entropy >= ENTROPY_THRESHOLD:
                print("WARNING: SUSPICIOUS FILE DETECTED!")

    def on_modified(self, event):
        if not event.is_directory:
            current_time = time.time()
            last_time = self.last_modified.get(event.src_path, 0)

            if current_time - last_time < 1:
                return

            self.last_modified[event.src_path] = current_time

            print("FILE MODIFIED:", event.src_path)

            time.sleep(0.5)

            entropy = calculate_file_entropy(event.src_path)

            print("Updated File Entropy:", round(entropy, 2))

            log_event(event.src_path, "MODIFIED", entropy)

            if entropy >= ENTROPY_THRESHOLD:
                print("WARNING: SUSPICIOUS FILE DETECTED!")
            
    def on_deleted(self, event):
        if not event.is_directory:
            print("FILE DELETED:", event.src_path)
            log_event(event.src_path, "DELETED")

    def on_moved(self, event):
        if not event.is_directory:
            print("FILE RENAMED:", event.src_path,
                  "TO", event.dest_path)
            log_event(event.dest_path, "RENAMED")


def start_monitor():
    folder_to_watch = "data"
    os.makedirs(folder_to_watch, exist_ok=True)
    create_table()

    event_handler = RDRSFileHandler()
    observer = Observer()

    observer.schedule(event_handler, folder_to_watch, recursive=True)
    observer.start()

    print("RDRS FILE MONITOR STARTED")
    print("Watching folder:", folder_to_watch)
    print("Press CTRL+C to stop monitoring")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()

    observer.join()
if __name__ == "__main__":
    start_monitor()
