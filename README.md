# Smart File Organizer

A Python utility that keeps a messy folder (like Downloads) tidy — automatically
sorting files into type-based subfolders, catching duplicates, and optionally
watching the folder in real time so new files get sorted the moment they land.

## Features

- **Sort by type** — files are moved into `Images/`, `Documents/`, `Audio/`,
  `Video/`, `Code/`, `Archives/`, or `Others/` based on extension.
- **Collision-safe moves** — if a filename already exists at the destination,
  it's automatically renamed (`file_1.ext`, `file_2.ext`, ...) instead of
  overwritten.
- **Duplicate detection** — scans recursively, hashes file contents (MD5),
  and moves exact duplicates into a `_duplicates/` folder.
- **Date-prefix renaming** — image/video files can be renamed with a
  `YYYY-MM-DD_` prefix based on their last-modified date (skips files
  already prefixed).
- **Live folder watching** — uses `watchdog` to monitor a folder and
  auto-sort new files as soon as they appear (e.g. watch your Downloads
  folder continuously).
- **Full logging** — every action is logged to both the console and
  `organizer.log`.
- **Safe test mode** — `create_test_folder()` generates a folder of dummy
  files so you can try it out without touching real data.

## Installation

```bash
git clone https://github.com/<your-username>/smart-file-organizer.git
cd smart-file-organizer
pip install -r requirements.txt
```

**requirements.txt**

## Usage

The script currently exposes its functions directly (a CLI entry point can
be added — see Roadmap). Typical usage from a Python shell or a small
wrapper script:

```python
from organizer import organize_folder, handle_duplicates, rename_by_date, watch_folder

# One-time sort of a folder by file type
organize_folder("path/to/Downloads")

# Find and quarantine duplicate files
handle_duplicates("path/to/Downloads")

# Prefix photos/videos with their date
rename_by_date("path/to/Downloads")

# Watch a folder and auto-sort new files as they arrive
watch_folder("path/to/Downloads")
```

Or just run the script directly to generate a safe test folder full of
dummy files to experiment on:

```bash
python organizer.py
```

## File Type Map

| Category  | Extensions |
|-----------|------------|
| Images    | jpg, jpeg, png, gif, webp, heic, bmp, svg |
| Documents | pdf, docx, xlsx, pptx, txt, csv |
| Audio     | mp3, wav, flac, aac |
| Video     | mp4, mkv, avi, mov |
| Code      | py, js, html, ipynb |
| Archives  | zip, rar, gz |
| Others    | anything not listed above |

## Logging

All actions (moves, renames, duplicates, errors) are logged with
timestamps to `organizer.log` in the working directory, as well as printed
to the console.

## Roadmap

- [ ] Add a proper `argparse` CLI (`--source`, `--dest`, `--dedupe`,
      `--rename-dates`, `--watch`) so the whole toolkit is runnable from
      one command
- [ ] Add a dry-run mode
- [ ] Add config file support for custom type mappings

## License

MIT
