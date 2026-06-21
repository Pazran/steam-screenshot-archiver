import os
import time
import requests
import shutil
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# --- CONFIGURATION ---
# Path to your Steam remote folder (e.g., .../userdata/<user_id>/760/remote/)
STEAM_SCREENSHOT_DIR = r"C:\Steam\userdata\<USERID>\760\remote" # Change to your steam remote directory
BACKUP_DIR = r"D:\Media\Screenshots" # Change to your backup folder
CACHE = {} # Cache App IDs to avoid spamming the Steam API

def get_game_title(app_id):
    if app_id in CACHE:
        return CACHE[app_id]
    
    try:
        url = f"https://store.steampowered.com/api/appdetails?appids={app_id}"
        response = requests.get(url).json()
        if response and response.get(app_id, {}).get('success'):
            title = response[app_id]['data']['name']
            # Clean title for filesystem safety
            clean_title = "".join([c for c in title if c.isalpha() or c.isdigit() or c in ' -_']).strip()
            CACHE[app_id] = clean_title
            return clean_title
    except Exception as e:
        print(f"API Error for AppID {app_id}: {e}")
    
    return f"Unknown_AppID_{app_id}"

class ScreenshotHandler(FileSystemEventHandler):
    def on_created(self, event):
        # We look for files created in the 'screenshots' subfolders
        if not event.is_directory and ".jpg" in event.src_path.lower():
            file_path = event.src_path
            norm_path = os.path.normpath(file_path)
            parts = norm_path.split(os.sep)

            if "thumbnails" in parts:
                return
            
            # Double check it's actually a JPG image file
            if ".jpg" in norm_path.lower():

                # Steam structure: .../760/remote/<AppID>/screenshots/<filename>.jpg
                try:
                    screenshots_index = parts.index("screenshots")
                    app_id = parts[screenshots_index - 1]
                except ValueError:
                    return # Not the folder structure we are looking for

                # Wait a brief moment to ensure Steam finished writing the file
                time.sleep(1)
                
                game_title = get_game_title(app_id)
                target_folder = os.path.join(BACKUP_DIR, game_title)
                os.makedirs(target_folder, exist_ok=True)
                
                dest_path = os.path.join(target_folder, os.path.basename(norm_path))
                
                if not os.path.exists(dest_path):
                    shutil.copy2(norm_path, dest_path)
                    print(f"[Copied] {os.path.basename(norm_path)} -> Screenshots/{game_title}/")

if __name__ == "__main__":
    event_handler = ScreenshotHandler()
    observer = Observer()
    observer.schedule(event_handler, STEAM_SCREENSHOT_DIR, recursive=True)
    observer.start()
    print(f"Watching for new Steam screenshots in {STEAM_SCREENSHOT_DIR}...")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()