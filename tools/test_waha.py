import requests
import os
from dotenv import load_dotenv

# Muat variabel dari .env
load_dotenv()

# Alamat lokal WAHA kamu
url = "http://localhost:3000/api/sendText"

# Ganti dengan nomor WA tujuan (misal nomor utamamu untuk ngetes)
# WAJIB pakai format: 628xxx@c.us (awalan 62 dan diakhiri @c.us)
nomor_tujuan = "62@c.us" # <---- masukkan nomor tujuannya

# Ambil API Key secara dinamis dari file .env
api_key = os.getenv("WAHA_API_KEY")

payload = {
    "chatId": nomor_tujuan,
    "text": "Halo! Keamanan API sudah diperbaiki. Ini pesan tes Bro! 🚀",
    "session": "default"
}

headers = {
    "accept": "application/json",
    "Content-Type": "application/json",
    "X-Api-Key": api_key 
}

# Mengeksekusi pengiriman pesan
response = requests.post(url, json=payload, headers=headers)

# Menampilkan hasil di terminal VS Code
print("Status Code:", response.status_code)
print("Respon:", response.text)