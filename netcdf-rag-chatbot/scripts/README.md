Download Google Drive NetCDF files

Steps (PowerShell):

1. Activate the project's virtualenv:

   .\float\Scripts\Activate.ps1

2. Install gdown (if not installed):

   pip install gdown

3. Edit `scripts/download_gdrive_files.py` and paste your list of links into DRIVE_LINKS.

4. Run the downloader:

   python scripts/download_gdrive_files.py

Notes:
- Files downloaded to `data/netcdf_files/` as `<file_id>.nc`.
- If files are private, you'll need an authenticated method; sign into Google or use `gdown --fuzzy` and follow its prompts.
- You can include Google Drive folder links (e.g. `https://drive.google.com/drive/folders/<folder_id>`).
   The script will call `gdown --folder` to download all files into `data/netcdf_files/<folder_id>/`.

Quota note:
- Google Drive may show a quota or limit error when downloading many files. `gdown` will report "can't download more than this limit." The downloader now retries with `--remaining-ok`, which will skip files blocked by quota and continue.
- If you still hit rate limits, either try again later, download the folder via the web UI, or copy files to a personal Drive folder and share that folder so `gdown` can access it.
