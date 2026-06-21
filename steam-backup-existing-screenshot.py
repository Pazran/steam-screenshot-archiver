import os
import time
import requests
import shutil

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

def migrate_backlog():
    print("Starting Steam screenshot backlog backup...")
    copied_count = 0
    skipped_count = 0

    # Walk through the entire Steam screenshot directory structure
    for root, dirs, files in os.walk(STEAM_SCREENSHOT_DIR):
        norm_path = os.path.normpath(root)
        parts = norm_path.split(os.sep)
        
        # Skip the thumbnails folders entirely
        if "thumbnails" in parts:
            continue
            
        # Ensure we are inside an actual screenshots folder
        if "screenshots" not in parts:
            continue
            
        try:
            screenshots_index = parts.index("screenshots")
            app_id = parts[screenshots_index - 1]
        except (ValueError, IndexError):
            continue

        # Process all JPEG files in this folder
        for filename in files:
            if filename.lower().endswith('.jpg'):
                src_path = os.path.join(root, filename)
                
                # Fetch the game title (uses cache if already looked up)
                game_title = get_game_title(app_id)
                target_folder = os.path.join(BACKUP_DIR, game_title)
                os.makedirs(target_folder, exist_ok=True)
                
                dest_path = os.path.join(target_folder, filename)
                
                # Copy if it doesn't already exist in the backup folder
                if not os.path.exists(dest_path):
                    shutil.copy2(src_path, dest_path)
                    print(f"[Copied] {filename} -> Screenshots/{game_title}/")
                    copied_count += 1
                    
                    # Polite delay to prevent spamming the Steam API for new game lookups
                    # (Only triggers when shifting to a brand new game folder)
                    time.sleep(0.1) 
                else:
                    skipped_count += 1

    print("\nMigration Complete!")
    print(f"Total screenshots copied: {copied_count}")
    print(f"Total duplicates skipped: {skipped_count}")

if __name__ == "__main__":
    # Quick sanity check on paths before running
    if not os.path.exists(STEAM_SCREENSHOT_DIR):
        print(f"Error: Steam directory not found at '{STEAM_SCREENSHOT_DIR}'")
    else:
        migrate_backlog()