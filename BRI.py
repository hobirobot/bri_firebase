import requests
import pandas as pd
from io import StringIO
from datetime import datetime
import time
import firebase_admin
from firebase_admin import credentials, firestore
import os




# === KONFIG FIREBASE ===
cred_path = "serviceAccountKey.json"

if not os.path.exists(cred_path):
    print(f"❌ File service account tidak ditemukan: {cred_path}")
    exit(1)

try:
    cred = credentials.Certificate(cred_path)
    firebase_admin.initialize_app(cred)
    print("✅ Firebase berhasil diinisialisasi")
except Exception as e:
    print("⚠️ Firebase sudah diinisialisasi sebelumnya:", e)

db = firestore.client()

url = "https://bri.co.id/kurs-detail"

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

def fetch_table(res):
    """Coba ambil tabel dengan 2 parser: lxml lalu html5lib"""
    for flavor in ["lxml", "html5lib"]:
        try:
            tables = pd.read_html(StringIO(res.text), flavor=flavor)
            if tables:
                print(f"✅ Tabel ditemukan dengan parser: {flavor}")
                return tables[0]
        except Exception as e:
            print(f"⚠️ Parser {flavor} gagal: {e}")
    return None

def save_to_firestore(df):
    """Simpan dataframe ke Firestore (replace data lama)"""
    kurs_ref = db.collection("kurs_bri")

    # hapus semua dokumen lama
    docs = kurs_ref.stream()
    count_deleted = 0
    for doc in docs:
        kurs_ref.document(doc.id).delete()
        count_deleted += 1
    print(f"🗑️ {count_deleted} dokumen lama dihapus")

    # simpan data baru
    count_new = 0
    for i, row in df.iterrows():
        kurs_ref.add(row.to_dict())
        count_new += 1

    print(f"☁️ {count_new} data baru berhasil di-upload ke Firestore")

# === MAIN SCRAPER ===
for attempt in range(3):  # retry max 3 kali
    try:
        res = requests.get(url, headers=headers, timeout=10)
        res.raise_for_status()

        df = fetch_table(res)
        if df is None:
            raise ValueError("No tables found in response")

        # Tambahkan kolom timestamp
        df["Update"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Simpan ke CSV (overwrite)
        df.to_csv("kurs_bri.csv", index=False, encoding="utf-8-sig")
        print("✅ Data berhasil disimpan ke kurs_bri.csv")

        # Tampilkan di terminal
        print("\n=== Semua Data Kurs BRI ===\n")
        print(df.to_string(index=False))

        # Simpan ke Firestore
        save_to_firestore(df)

        break

    except Exception as e:
        print(f"⚠️ Percobaan {attempt+1} gagal: {e}")
        if attempt == 2:  # kalau sudah 3x tetap gagal
            with open("debug.html", "w", encoding="utf-8") as f:
                f.write(res.text if 'res' in locals() else "Tidak ada response")
            print("❌ Gagal scrap data. HTML disimpan ke debug.html untuk analisis.")
        else:
            time.sleep(2)  # tunggu 2 detik sebelum retry
