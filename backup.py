import os
import zipfile
from datetime import datetime

# Nama folder project (misalnya bri-scraper)
project_folder = os.path.dirname(os.path.abspath(__file__))
#backup_name = f"backup_bri_scraper_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"


backup_name = f"backup_perjam_fire_csv_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"


# File/folder yang diabaikan
exclude = ["venv", "__pycache__", ".git", "backup.py", "restore.py"]

def zipdir(path, ziph):
    for root, dirs, files in os.walk(path):
        # Skip folder tertentu
        dirs[:] = [d for d in dirs if d not in exclude]
        for file in files:
            if file in exclude:
                continue
            filepath = os.path.join(root, file)
            arcname = os.path.relpath(filepath, path)
            ziph.write(filepath, arcname)

with zipfile.ZipFile(backup_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
    zipdir(project_folder, zipf)

print(f"✅ Backup selesai: {backup_name}")
