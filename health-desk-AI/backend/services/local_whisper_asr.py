import torch
from transformers import pipeline
import asyncio
import io
import soundfile as sf

class LocalWhisperASR:
    def __init__(self):
        self.device = "cuda:0" if torch.cuda.is_available() else "cpu"
        self.torch_dtype = torch.float16 if torch.cuda.is_available() else torch.float32
        
        print(f"🔧 Initializing Whisper on {self.device}...")
        try:
            self.pipe = pipeline(
                "automatic-speech-recognition",
                model="openai/whisper-small",
                device=self.device,
            )
            print("✅ Whisper model loaded successfully!")
        except Exception as e:
            print(f"❌ Failed to load Whisper: {e}")
            self.pipe = None
        
        self.supported_languages = {
            'en': 'english', 'hi': 'hindi', 'ta': 'tamil', 'te': 'telugu',
            'kn': 'kannada', 'ml': 'malayalam', 'mr': 'marathi', 'bn': 'bengali',
            'gu': 'gujarati', 'pa': 'punjabi', 'or': 'odia', 'as': 'assamese',
            'ur': 'urdu', 'sa': 'sanskrit'
        }
    
    async def transcribe(self, audio_data: bytes, language: str = "en") -> str:
        if not self.pipe:
            return f"ASR service unavailable - Audio received: {len(audio_data)} bytes"
            
        try:
            audio_array, sample_rate = sf.read(io.BytesIO(audio_data))
            
            # Resample if needed
            if sample_rate != 16000:
                import librosa
                audio_array = librosa.resample(audio_array, orig_sr=sample_rate, target_sr=16000)
            
            result = self.pipe(
                audio_array,
                generate_kwargs={"language": language}
            )
            
            text = result.get('text', '').strip()
            print(f"🎤 Transcribed ({language}): {text}")
            return text
            
        except Exception as e:
            print(f"❌ ASR Error: {e}")
            return f"Speech processing failed: {str(e)}"