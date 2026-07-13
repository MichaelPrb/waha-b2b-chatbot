"""
LLM Inference and Load Balancing Module
Manages Google Gemini API rotation and multimodal content generation.
"""

import os
import itertools
from typing import List, Dict, Tuple, Optional, Any
from google import genai
from google.genai import types

_raw_keys = os.getenv('GEMINI_API_KEY', '')
_api_keys = [k.strip() for k in _raw_keys.split(',') if k.strip()]

if not _api_keys:
    raise RuntimeError("GEMINI_API_KEY environment variable is not set.")

_key_iterator = itertools.cycle(_api_keys)

def _get_next_api_key() -> str:
    """Retrieve the next API key in the round-robin queue."""
    return next(_key_iterator)

def proses_pesan_ai(
    riwayat_obrolan: List[Dict[str, str]], 
    teks_baru: str, 
    image_bytes: Optional[bytes], 
    mimetype: Optional[str], 
    instruksi_sistem: str
) -> Tuple[str, Dict[str, Any]]:
    """
    Execute LLM inference with context window and multimodal support.
    
    Args:
        riwayat_obrolan: Prior conversational context.
        teks_baru: Current user input.
        image_bytes: Raw binary image data.
        mimetype: Image MIME type.
        instruksi_sistem: System prompt configuration.
        
    Returns:
        A tuple containing the generated text response and token usage metadata.
    """
    api_key = _get_next_api_key()
    client = genai.Client(api_key=api_key)
    
    parts_pesan_baru = []
    
    if image_bytes and mimetype:
        parts_pesan_baru.append(types.Part.from_bytes(data=image_bytes, mime_type=mimetype))
        parts_pesan_baru.append(types.Part.from_text(text="\n[System: Analisis media terlampir berdasarkan instruksi database stok.]"))
        
    if teks_baru:
        parts_pesan_baru.append(types.Part.from_text(text=teks_baru))
    elif not parts_pesan_baru:
        parts_pesan_baru.append(types.Part.from_text(text="[System: Input teks kosong]"))

    contents = [
        types.Content(role=msg['role'], parts=[types.Part.from_text(text=msg['text'])])
        for msg in riwayat_obrolan
    ]
    contents.append(types.Content(role="user", parts=parts_pesan_baru))

    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash', 
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=instruksi_sistem,
                temperature=0.3 
            )
        )
        
        token_info = {}
        if hasattr(response, 'usage_metadata'):
            token_info = {
                "total_tokens": getattr(response.usage_metadata, 'total_token_count', 0),
                "prompt_tokens": getattr(response.usage_metadata, 'prompt_token_count', 0),
                "candidates_tokens": getattr(response.usage_metadata, 'candidates_token_count', 0)
            }
            
        return response.text, token_info
        
    except Exception as e:
        print(f"LLM inference exception: {e}")
        return "Mohon maaf, sistem sedang memproses terlalu banyak permintaan. Silakan coba beberapa saat lagi.", {}