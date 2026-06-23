# Steam Screenshot Archiver

A Python-based toolset for automatically backing up and organizing Steam game screenshots from your Steam library to a centralized backup location.

## Features

- **Real-time Monitoring**: Watchdog-based real-time monitoring that copies new screenshots as soon as they are created in Steam
- **Backlog Migration**: One-time script to migrate existing screenshots from your Steam remote folder to organized backups
- **Automatic Game Title Detection**: Fetches game titles from the Steam API and organizes screenshots by game name
- **Duplicate Prevention**: Automatically skips already backed-up screenshots
- **API Rate Limiting**: Built-in caching and delays to avoid spamming the Steam API

## Project Structure

```text
steam-screenshot-archiver/
|   |--- steam-screenshot-watcher.py    # Real-time screenshot monitor (run this for ongoing backup)
|   |--- steam-backup-existing-screenshot.py  # One-time migration script for existing screenshots
|   |--- requirements.txt               # Python dependencies
|   |--- README.md                      # This file
```

## Installation

1. Clone or download the repository to your desired location
2. Install dependencies:
   pip install -r requirements.txt

## Configuration

Both scripts use configuration variables at the top of each file. Edit these paths before running:

### Required Settings

- STEAM_SCREENSHOT_DIR: Path to your Steam remote screenshot folder  
  Example: C:\Steam\userdata\123456789\760\remote
  
- BACKUP_DIR: Your desired backup location for organized screenshots  
  Example: D:\Media\Screenshots

### How to Find Your Steam Screenshot Directory

1. Open Steam -> Settings -> Downloads -> Download Folders
2. Navigate to your Steam installation folder
3. Go to userdata/<USER_ID>/760/remote/
4. Your screenshots are in folders like: <AppID>/screenshots/

## Usage

### Option 1: Real-time Backup (Recommended)

Run the watcher script continuously for automatic backup of new screenshots:

python steam-screenshot-watcher.py

This will:
- Monitor your Steam screenshot directory recursively
- Copy new .jpg files as soon as they are created
- Organize them by game title in BACKUP_DIR/
- Skip duplicates automatically

### Option 2: One-time Migration

Run the migration script to back up all existing screenshots at once:

python steam-backup-existing-screenshot.py

This will:
- Walk through your entire Steam screenshot directory
- Copy all .jpg files (excluding thumbnails)
- Organize by game title
- Skip already backed-up duplicates
- Report total copied and skipped counts

## Output Structure

After running, your backup folder will be organized like this:

```text
D:\Media\Screenshots/
|   |--- Half-Life 2/
|       |--- screenshot_001.jpg
|       |--- screenshot_002.jpg
|   |--- Portal 2/
|       |--- screenshot_003.jpg
|       |--- screenshot_004.jpg
|   |--- Counter-Strike 2/
|       |--- screenshot_005.jpg
```

## Dependencies

- requests (>=2.28.0): For Steam API calls to fetch game titles
- watchdog (>=3.0.0): For real-time file system monitoring

## Troubleshooting

### "Steam directory not found" error
Make sure STEAM_SCREENSHOT_DIR points to the correct path. The folder should contain subdirectories like <AppID>/screenshots/.

### Slow API responses
The scripts cache game titles and include small delays between new game lookups to be polite to the Steam API.

### Thumbnails being copied
The scripts automatically skip any files in folders containing "thumbnails" - these are low-res previews that do not need backing up.

## License

MIT License - feel free to use, modify, and distribute.

## Notes

- The watcher script runs continuously until interrupted (Ctrl+C)
- Both scripts maintain an in-memory cache of game titles for efficiency
- File permissions and ownership are preserved during copy operations (shutil.copy2)

