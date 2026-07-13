import json
import sqlite3
from typing import List, Dict, Tuple

DB_PATH = 'database/waha_saas.db'
_MAX_HISTORY_LENGTH = 20

def _get_db_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def dapatkan_riwayat(nomor_pengirim: str) -> List[Dict[str, str]]:
    conn = _get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT role, pesan 
        FROM (
            SELECT role, pesan, created_at 
            FROM chat_sessions 
            WHERE nomor_pengirim = ? 
            ORDER BY created_at DESC 
            LIMIT ?
        ) sub 
        ORDER BY created_at ASC
    ''', (nomor_pengirim, _MAX_HISTORY_LENGTH))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [{"role": row["role"], "text": row["pesan"]} for row in rows]

def simpan_riwayat(nomor_pengirim: str, teks_user: str, teks_model: str) -> None:
    conn = _get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "INSERT INTO chat_sessions (nomor_pengirim, role, pesan) VALUES (?, ?, ?)", 
            (nomor_pengirim, "user", teks_user)
        )
        cursor.execute(
            "INSERT INTO chat_sessions (nomor_pengirim, role, pesan) VALUES (?, ?, ?)", 
            (nomor_pengirim, "model", teks_model)
        )
        conn.commit()
    except sqlite3.Error as e:
        print(f"Database insertion error for {nomor_pengirim}: {e}")
        conn.rollback()
    finally:
        conn.close()

def muat_data_klien() -> Tuple[str, str, str, str]:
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
        conn = _get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM inventory")
        rows = cursor.fetchall()
        
        if rows:
            columns = [description[0] for description in cursor.description]
            header = " | ".join(columns)
            data_stok = header + "\n"
            
            for row in rows:
                row_data = " | ".join(str(item) for item in row)
                data_stok += row_data + "\n"
        
        conn.close()
    except sqlite3.Error as e:
        print(f"Failed to query inventory data: {e}")
        
    return nama_toko, nama_cs, aturan_closing, data_stok