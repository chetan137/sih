"""Download multiple Google Drive files into the project's data/netcdf_files folder.

Usage:
  1. Activate the project's venv: .\float\Scripts\Activate.ps1
  2. Install gdown if needed: pip install gdown
  3. Run: python scripts/download_gdrive_files.py

Notes:
  - This script expects public or shared Drive links. If files require authentication,
    sign in to Google or use an authenticated method (not covered here).
"""
from pathlib import Path
import re
import subprocess
import sys

DRIVE_LINKS = [
    # Paste your list of links here (file or folder links). Replace with the full list.
    # Example file links:
    "https://drive.google.com/file/d/12A0xoUEpliWlAQtBjCK-gugbcmU1uAg_/view?usp=drive_link",
    "https://drive.google.com/file/d/1J2sWsi_h_mmfEWdDi_kYbZC3WSFeTvat/view?usp=drive_link",
    # Example folder link (the folder you provided):
    "https://drive.google.com/drive/folders/1N9so6jBnVaL1Ud-JiUsmF8DL2VrOYyEI",
    # add the rest...
]

OUT_DIR = Path(__file__).parent.parent / "data" / "netcdf_files"

def extract_id(link: str) -> str:
    # file link pattern: /d/<id>/
    m = re.search(r"/d/([A-Za-z0-9_-]+)", link)
    if m:
        return m.group(1)
    # folder link pattern: /folders/<id>
    m = re.search(r"/folders/([A-Za-z0-9_-]+)", link)
    if m:
        return m.group(1)
    # query param id pattern: ?id=<id>
    m = re.search(r"[?&]id=([A-Za-z0-9_-]+)", link)
    if m:
        return m.group(1)
    raise ValueError(f"Could not extract id from link: {link}")

def run_gdown(file_id: str, out_path: Path):
    url = f"https://drive.google.com/uc?id={file_id}"
    print(f"Downloading {file_id} -> {out_path}")
    cmd = [sys.executable, "-m", "gdown", url, "-O", str(out_path)]
    try:
        subprocess.check_call(cmd)
    except subprocess.CalledProcessError as e:
        print(f"Initial download failed for {file_id}: {e}. Retrying with --remaining-ok...")
        fallback = [sys.executable, "-m", "gdown", "--remaining-ok", url, "-O", str(out_path)]
        subprocess.check_call(fallback)


def run_gdown_folder(folder_id: str, out_dir: Path):
    url = f"https://drive.google.com/drive/folders/{folder_id}"
    print(f"Downloading folder {folder_id} -> {out_dir}")
    cmd = [sys.executable, "-m", "gdown", "--folder", url, "-O", str(out_dir)]
    try:
        subprocess.check_call(cmd)
    except subprocess.CalledProcessError as e:
        print(f"Folder download failed: {e}. Retrying with --remaining-ok flag...")
        fallback = [sys.executable, "-m", "gdown", "--folder", "--remaining-ok", url, "-O", str(out_dir)]
        subprocess.check_call(fallback)

def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for link in DRIVE_LINKS:
        try:
            # Folder link
            if "/folders/" in link or "drive/folders" in link:
                folder_id = extract_id(link)
                # Download all files in folder into a subdirectory named by the folder id
                target_dir = OUT_DIR / folder_id
                if target_dir.exists() and any(target_dir.iterdir()):
                    print(f"Skipping existing folder: {target_dir}")
                    continue
                run_gdown_folder(folder_id, target_dir)
                continue

            # File link
            file_id = extract_id(link)
            out_file = OUT_DIR / f"{file_id}.nc"
            if out_file.exists():
                print(f"Skipping existing file: {out_file}")
                continue
            run_gdown(file_id, out_file)
        except Exception as e:
            print(f"Error downloading {link}: {e}")

    print("Done. Check files in:", OUT_DIR)

if __name__ == '__main__':
    main()
