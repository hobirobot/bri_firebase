import requests
import pandas as pd
from bs4 import BeautifulSoup
from datetime import datetime

# URL kurs detail BRI
url = "https://bri.co.id/kurs-detail"

# Request ke halaman
res = requests.get(url, timeout=10)
soup = BeautifulSoup(res.text, "html.parser")

# Cari tabel kurs
table = soup.find("table")

# Ambil header
headers = [th.text.strip() for th in table.find_all("th")]

# Ambil data tiap baris
rows = []
for tr in table.find_all("tr")[1:]:
    cols = [td.text.strip().replace(".", "").replace(",", ".") for td in tr.find_all("td")]
    if cols:
        rows.append(cols)

# Buat dataframe
df = pd.DataFrame(rows, columns=headers)

# Tambah kolom tanggal update
df["Update"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# Simpan ke CSV
df.to_csv("kurs_bri.csv", index=False, encoding="utf-8-sig")

print("✅ Data kurs BRI berhasil disimpan ke kurs_bri.csv")
print(df.head())
