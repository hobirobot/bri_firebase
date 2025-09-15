import os
import zipfile

# Nama file backup yang mau direstore
backup_file = "backup_perjam_fire_csv_20250913_104811.zip"  # ganti sesuai nama file backup kamu
restore_folder = "backup_perjam_fire_csv_20250913_104811"

# Pastikan file ada
if not os.path.exists(backup_file):
    print(f"❌ File backup tidak ditemukan: {backup_file}")
    exit(1)

# Buat folder restore
if not os.path.exists(restore_folder):
    os.makedirs(restore_folder)

# Extract file zip ke restore_folder
with zipfile.ZipFile(backup_file, 'r') as zip_ref:
    zip_ref.extractall(restore_folder)

print(f"✅ Restore selesai! Project disalin ke folder: {restore_folder}")

