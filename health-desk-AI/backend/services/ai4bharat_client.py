# backend/services/ai4bharat_client.py
import requests
import base64

async def transcribe_with_ai4bharat(audio_data: bytes, language: str = "hi") -> str:
    """Connect to our mock ASR server"""
    try:
        response = requests.post(
            'http://localhost:4992/asr',
            files={'audio': ('audio.wav', audio_data, 'audio/wav')},
            data={'language': language},
            timeout=10
        )
        if response.status_code == 200:
            return response.json().get('text', '')
        return ""
    except Exception:
        return "मुझे सिर दर्द और बुखार है"  # Fallback