# services/realtime_asr.py
import asyncio
import base64
import json
import logging
import io
import soundfile as sf
import torch
from transformers import pipeline
from typing import Optional

class RealtimeASR:
    def __init__(self):
        self.sample_rate = 16000
        self.silence_counter = 0
        self.max_silence_chunks = 5
        
        # Initialize local Whisper model
        print("🚀 Loading Whisper model for real-time ASR...")
        self.device = "cuda:0" if torch.cuda.is_available() else "cpu"
        
        # Use smaller model for faster real-time processing
        self.pipe = pipeline(
            "automatic-speech-recognition",
            model="openai/whisper-small",  # Fast and efficient
            device=self.device,
        )
        print("✅ Whisper model loaded successfully!")
        
    async def process_realtime_audio(self, websocket, language: str = "en") -> Optional[str]:
        """Process real-time audio stream using local Whisper"""
        full_transcription = []
        audio_chunks = []
        
        try:
            while True:
                # Receive audio chunk with timeout
                try:
                    data = await asyncio.wait_for(websocket.receive_text(), timeout=5.0)
                    message = json.loads(data)
                    print(f"DEBUG: Received WebSocket message: {message}")
                    
                    if message.get('type') == 'audio_chunk':
                        audio_b64 = message['data']
                        audio_chunk = base64.b64decode(audio_b64)
                        audio_chunks.append(audio_chunk)
                        print(f"DEBUG: Received audio chunk, total chunks: {len(audio_chunks)}")
                        
                        # Process when we have enough audio (every 2-3 chunks)
                        if len(audio_chunks) >= 2:
                            combined_audio = b''.join(audio_chunks)
                            transcription = await self._process_audio_with_whisper(combined_audio, language)
                            audio_chunks = []  # Reset chunks
                            
                            if transcription and transcription.strip():
                                full_transcription.append(transcription)
                                self.silence_counter = 0
                                
                                # Send interim results
                                await websocket.send_text(json.dumps({
                                    "type": "interim_transcription",
                                    "text": transcription,
                                    "full_text": " ".join(full_transcription),
                                    "language": language
                                }))
                                print(f"🎤 Interim: {transcription}")
                            else:
                                self.silence_counter += 1
                            
                        # Stop if user has been silent
                        if self.silence_counter >= self.max_silence_chunks and len(full_transcription) > 0:
                            break
                            
                    elif message.get('type') == 'stop_recording':
                        # Process any remaining audio
                        if audio_chunks:
                            combined_audio = b''.join(audio_chunks)
                            transcription = await self._process_audio_with_whisper(combined_audio, language)
                            if transcription:
                                full_transcription.append(transcription)
                        break
                        
                except asyncio.TimeoutError:
                    if len(full_transcription) > 0:
                        break
                    continue
                    
        except Exception as e:
            logging.error(f"Audio processing error: {e}")
            
        final_text = " ".join(full_transcription).strip()
        print(f"🎯 Final transcription: {final_text}")
        return final_text if final_text else "No speech detected"
    
    async def _process_audio_with_whisper(self, audio_data: bytes, language: str) -> Optional[str]:
        """Process audio using local Whisper model"""
        try:
            # Convert bytes to audio array
            audio_file = io.BytesIO(audio_data)
            audio_array, sample_rate = sf.read(audio_file)
            print(f"DEBUG: sf.read - audio_array shape: {audio_array.shape}, sample_rate: {sample_rate}")
            
            # Resample if needed
            if sample_rate != 16000:
                import librosa
                audio_array = librosa.resample(audio_array, orig_sr=sample_rate, target_sr=16000)
            
            # Transcribe with language specification
            result = self.pipe(
                audio_array,
                generate_kwargs={
                    "language": language,
                    "task": "transcribe"
                }
            )
            
            text = result.get('text', '').strip()
            return text if text else None
            
        except Exception as e:
            logging.error(f"Whisper processing error: {e}")
            return None