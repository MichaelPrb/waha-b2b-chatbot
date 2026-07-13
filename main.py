"""
Main Application Entry Point
Initializes the Flask server, routes incoming webhooks, and orchestrates asynchronous processing.
"""

from dotenv import load_dotenv
load_dotenv()

import time
import threading
from typing import Dict, Any, Tuple
from flask import Flask, request

from core import waha_client
from core import ai_koki
from database import data_manager

app = Flask(__name__)

_jeda_waktu: Dict[str, threading.Timer] = {}
_buffer_pesan: Dict[str, Dict[str, Any]] = {}
DEBOUNCE_DELAY_SECONDS = 4.0

def eksekusi_bot(nomor_pengirim: str, pesan_gabungan: str, has_media: bool, media_url: str) -> None:
    """Delegate processing to the respective modules."""
    try:
        time.sleep(2)
        waha_client.tandai_dibaca(nomor_pengirim)
        waha_client.atur_status_mengetik(nomor_pengirim, True)
        
        nama_toko, nama_cs, aturan_closing, data_stok = data_manager.muat_data_klien()
        riwayat_obrolan = data_manager.dapatkan_riwayat(nomor_pengirim)
        
        instruksi_sistem = (
            f"Anda bertugas sebagai {nama_cs}, representatif dari {nama_toko}.\n"
            f"Data stok dan harga saat ini:\n{data_stok}\n\n"
            f"Panduan Interaksi:\n"
            f"1. Gunakan bahasa Indonesia kasual dan sopan layaknya admin toko online.\n"
            f"2. Jika memberikan informasi barang, gunakan format list (Nama Barang dan Harga).\n"
            f"3. Ketentuan transaksi: {aturan_closing}\n"
            f"4. Jika pelanggan melampirkan gambar, identifikasi produk berdasarkan data."
        )

        image_bytes = None
        mimetype = None
        if has_media:
            mimetype, image_bytes = waha_client.download_media_waha(media_url)
            if not image_bytes:
                waha_client.balas_pesan(nomor_pengirim, "Maaf, gambar gagal dimuat. Bisa tolong sebutkan nama produknya?")
                waha_client.atur_status_mengetik(nomor_pengirim, False)
                return

        teks_balasan, info_token = ai_koki.proses_pesan_ai(
            riwayat_obrolan=riwayat_obrolan,
            teks_baru=pesan_gabungan,
            image_bytes=image_bytes,
            mimetype=mimetype,
            instruksi_sistem=instruksi_sistem
        )

        teks_log_user = f"[Pelanggan mengirim gambar] {pesan_gabungan}" if has_media else pesan_gabungan
        data_manager.simpan_riwayat(nomor_pengirim, teks_log_user, teks_balasan)

        time.sleep(1)
        waha_client.balas_pesan(nomor_pengirim, teks_balasan)
        waha_client.atur_status_mengetik(nomor_pengirim, False)
        
        print(f"Processed response for {nomor_pengirim}. Total tokens: {info_token.get('total_tokens', 0)}")
        
    except Exception as e: 
        print(f"Critical execution error for {nomor_pengirim}: {e}")
        waha_client.atur_status_mengetik(nomor_pengirim, False)

def proses_antrean_pesan(nomor_pengirim: str) -> None:
    """Consume the message buffer and initiate the async worker thread."""
    data_buffer = _buffer_pesan.pop(nomor_pengirim, None)
    
    if data_buffer:
        pesan_gabungan = " \n ".join(data_buffer["teks"])
        has_media_final = data_buffer["has_media"]
        media_url_final = data_buffer["media_url"]
        
        threading.Thread(
            target=eksekusi_bot, 
            args=(nomor_pengirim, pesan_gabungan, has_media_final, media_url_final)
        ).start()

@app.route('/webhook', methods=['POST'])
def terima_pesan() -> Tuple[str, int]:
    """Flask route handler for incoming WAHA webhooks."""
    data = request.json
    if not data or data.get('event') != 'message':
        return "Ignored", 200

    payload = data.get('payload', {})
    if payload.get('fromMe', False):
        return "Ignored", 200

    nomor = payload.get('from')
    pesan = payload.get('body', '')
    has_media = payload.get('hasMedia', False)
    
    media_url = payload['media'].get('url') if has_media and 'media' in payload else None
    pesan_final = pesan
    
    if payload.get('hasQuotedMsg'):
        teks_yang_direply = payload.get('quotedMsg', {}).get('body', '')
        pesan_final = f"[Konteks: Pelanggan membalas pesan '{teks_yang_direply}']\n{pesan}"

    if pesan_final or has_media:
        if nomor not in _buffer_pesan:
            _buffer_pesan[nomor] = {"teks": [], "has_media": False, "media_url": None}
        
        if pesan_final:
            _buffer_pesan[nomor]["teks"].append(pesan_final)
        if has_media:
            _buffer_pesan[nomor]["has_media"] = True
            _buffer_pesan[nomor]["media_url"] = media_url

        if nomor in _jeda_waktu:
            _jeda_waktu[nomor].cancel()
        
        timer = threading.Timer(DEBOUNCE_DELAY_SECONDS, proses_antrean_pesan, args=[nomor])
        _jeda_waktu[nomor] = timer
        timer.start()
            
    return "OK", 200

if __name__ == '__main__':
    print("Initializing Application Server on port 5000...")
    app.run(port=5000, debug=False, use_reloader=False)