"""
WAHA API Client Module
Handles all outgoing HTTP requests to the WhatsApp HTTP API (WAHA) service.
"""

import os
import requests
from typing import Optional, Dict, Tuple

WAHA_BASE_URL = os.getenv("WAHA_BASE_URL", "http://localhost:3000/api")
WAHA_API_KEY = os.getenv("WAHA_API_KEY")

def _get_headers() -> Dict[str, str]:
    """Construct standard HTTP headers for WAHA API requests."""
    headers = {"Content-Type": "application/json", "Accept": "*/*"}
    if WAHA_API_KEY:
        headers["X-Api-Key"] = WAHA_API_KEY
    return headers

def balas_pesan(nomor_tujuan: str, teks_balasan: str) -> None:
    """Send a text message to a specific WhatsApp number."""
    url = f"{WAHA_BASE_URL}/sendText"
    payload = {"chatId": nomor_tujuan, "text": teks_balasan, "session": "default"}
    
    try:
        requests.post(url, json=payload, headers=_get_headers())
    except requests.RequestException as e:
        print(f"Request failed (balas_pesan) for {nomor_tujuan}: {e}")

def tandai_dibaca(nomor_tujuan: str) -> None:
    """Mark a chat as read."""
    url = f"{WAHA_BASE_URL}/sendSeen"
    payload = {"chatId": nomor_tujuan, "session": "default"}
    try:
        requests.post(url, json=payload, headers=_get_headers())
    except requests.RequestException as e:
        print(f"Request failed (tandai_dibaca) for {nomor_tujuan}: {e}")

def atur_status_mengetik(nomor_tujuan: str, sedang_mengetik: bool = True) -> None:
    """Toggle the typing indicator on or off for a specific chat."""
    endpoint = "startTyping" if sedang_mengetik else "stopTyping"
    url = f"{WAHA_BASE_URL}/{endpoint}"
    payload = {"chatId": nomor_tujuan, "session": "default"}
    try:
        requests.post(url, json=payload, headers=_get_headers())
    except requests.RequestException as e:
        print(f"Request failed (atur_status_mengetik): {e}")

def download_media_waha(media_url: Optional[str]) -> Tuple[Optional[str], Optional[bytes]]:
    """Download media payload from WAHA internal URLs."""
    if not media_url:
        return None, None

    normalized_url = f"{WAHA_BASE_URL}/{media_url.split('api/')[-1]}" if "api/" in media_url else media_url
    
    try:
        response = requests.get(normalized_url, headers=_get_headers())
        if response.status_code == 200:
            mimetype = response.headers.get('Content-Type', 'image/jpeg')
            return mimetype, response.content 
        print(f"Media download failed. HTTP Status: {response.status_code}")
    except requests.RequestException as e:
        print(f"Connection error during media download: {e}")
        
    return None, None