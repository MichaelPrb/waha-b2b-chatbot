"""
Data Management Module
Handles I/O operations for client profiles, inventory CSV, and temporary state management.
"""

import json
import pandas as pd
from typing import List, Dict, Tuple

_sesi_obrolan: Dict[str, List[Dict[str, str]]] = {}
_MAX_HISTORY_LENGTH = 20

def dapatkan_riwayat(nomor_pengirim: str) -> List[Dict[str, str]]:
    """Retrieve conversational history for a given user."""
    if nomor_pengirim not in _sesi_obrolan:
        _sesi_obrolan[nomor_pengirim] = []
    return _sesi_obrolan[nomor_pengirim]

def simpan_riwayat(nomor_pengirim: str, teks_user: str, teks_model: str) -> None:
    """Store new interaction and enforce sliding window memory constraints."""
    if nomor_pengirim not in _sesi_obrolan:
        _sesi_obrolan[nomor_pengirim] = []
        
    _sesi_obrolan[nomor_pengirim].extend([
        {"role": "user", "text": teks_user},
        {"role": "model", "text": teks_model}
    ])
    
    if len(_sesi_obrolan[nomor_pengirim]) > _MAX_HISTORY_LENGTH:
        _sesi_obrolan[nomor_pengirim] = _sesi_obrolan[nomor_pengirim][-_MAX_HISTORY_LENGTH:]

def muat_data_klien() -> Tuple[str, str, str, str]:
    """Load client configuration and inventory data."""
    nama_toko, nama_cs, aturan_closing = "Toko Kami", "Admin", ""
    data_stok = "Data stok tidak tersedia."
    
    try:
        with open('config/profil_klien.json', 'r') as file:
            profil = json.load(file)
            nama_toko = profil.get("nama_toko", nama_toko)
            nama_cs = profil.get("nama_cs", nama_cs)
            aturan_closing = profil.get("aturan_closing", aturan_closing)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Failed to load client profile: {e}")

    try:
        df = pd.read_csv('database/stok.csv') 
        data_stok = df.to_string(index=False)
    except (FileNotFoundError, pd.errors.EmptyDataError) as e:
        print(f"Failed to load inventory data: {e}")
        
    return nama_toko, nama_cs, aturan_closing, data_stok