import os
import json
import asyncio
import base64 
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from services.realtime_asr import RealtimeASR  # ✅ Correct import
from services.clinic_finder import ClinicFinder  # ✅ Add this
from dotenv import load_dotenv

load_dotenv()


# Initialize FastAPI
app = FastAPI(
    title="Health Desk Agent - Real Time",
    description="Real-time multilingual healthcare triage system",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AudioProcessor:
    """Handles real-time audio processing with Local Whisper ASR"""
    
    async def process_realtime_audio(self, websocket: WebSocket, language: str = "en") -> str:
        """Process real-time audio stream from WebSocket"""
        full_text = []
        
        try:
            # Initialize ASR service
            from services.local_whisper_asr import LocalWhisperASR
            asr_service = LocalWhisperASR()
            print(f"🎤 Starting real-time ASR in {language}")
            
            while True:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=10.0)
                message = json.loads(data)
                
                if message.get('type') == 'audio_chunk':
                    # Process audio with Local Whisper
                    audio_bytes = base64.b64decode(message['data'])
                    print(f"📦 Received audio: {len(audio_bytes)} bytes")
                    
                    transcription = await asr_service.transcribe(audio_bytes, language)
                    print(f"🎯 ASR Output: '{transcription}'")
                    
                    full_text.append(transcription)
                    
                    # Send interim results
                    await websocket.send_text(json.dumps({
                        "type": "interim_transcription",
                        "text": transcription,
                        "full_text": " ".join(full_text),
                        "language": language
                    }))
                    
                elif message.get('type') == 'stop_recording':
                    break
                    
        except asyncio.TimeoutError:
            print("⏰ Audio recording timeout")
        except Exception as e:
            print(f"❌ Audio processing error: {e}")
            
        final_text = " ".join(full_text) if full_text else "No speech detected"
        print(f"📝 FINAL TRANSCRIPTION: '{final_text}'")
        return final_text

async def analyze_symptoms_with_fallback(text: str) -> dict:
    """Medical analysis with comprehensive fallback"""
    try:
        from services.symptom_analyzer import MedicalTriageAnalyzer
        medical_analyzer = MedicalTriageAnalyzer()
        assessment = await medical_analyzer.analyze_symptoms(text)
        print(f"🏥 Medical Analysis Completed: {assessment.get('emergency_level', 'unknown')}")
        return assessment
    except Exception as e:
        print(f"⚠️ Medical analysis failed, using fallback: {e}")
        return {
            "identified_symptoms": ["Symptoms being analyzed"],
            "emergency_level": "medium",
            "immediate_actions": [
                "Consult a healthcare professional",
                "Monitor your symptoms",
                "Rest and stay hydrated"
            ],
            "potential_risks": ["Condition may require medical attention"],
            "urgency_score": 5,
            "requires_immediate_attention": False
        }

async def find_nearby_clinics_with_fallback(lat: float, lon: float, emergency_level: str = "medium") -> list:
    """Find clinics with OpenStreetMap API and fallback"""
    try:
        clinic_finder = ClinicFinder()
        clinics = await clinic_finder.get_recommended_clinics(lat, lon, emergency_level)
        print(f"📍 Found {len(clinics)} clinics nearby")
        return clinics
    except Exception as e:
        print(f"⚠️ Clinic finder failed, using fallback: {e}")
        # Fallback mock clinics
        return [
            {
                "name": "Local Health Center",
                "type": "government",
                "speciality": "General Medicine",
                "address": "Check local directory for nearest facility",
                "latitude": lat + 0.01,
                "longitude": lon + 0.01,
                "distance_km": 1.5,
                "emergency_services": True,
                "priority_score": 8
            },
            {
                "name": "Community Clinic", 
                "type": "ngo",
                "speciality": "Primary Care",
                "address": "Available in most residential areas",
                "latitude": lat - 0.01,
                "longitude": lon + 0.02,
                "distance_km": 2.3,
                "emergency_services": False,
                "priority_score": 7
            }
        ]

@app.websocket("/ws/health-assessment")
async def health_assessment_websocket(websocket: WebSocket):
    await websocket.accept()
    print("✅ WebSocket connected")
    
    try:
        # Receive location and language
        location_data = await websocket.receive_text()
        data = json.loads(location_data)
        latitude = data.get('latitude', 0)
        longitude = data.get('longitude', 0)
        language = data.get('language', 'en')
        
        print(f"🌍 Processing in language: {language}")
        
        await websocket.send_text(json.dumps({
            "status": "ready", 
            "message": f"Start speaking in {language}..."
        }))
        
        # ✅ USE THE CORRECT CLASS - RealtimeASR from services
        asr_processor = RealtimeASR()  # This uses your services/realtime_asr.py class
        transcribed_text = await asr_processor.process_realtime_audio(websocket, language)
        
        print(f"📝 FINAL: '{transcribed_text}'")
        
        # Medical analysis
        from services.symptom_analyzer import MedicalTriageAnalyzer
        medical_analyzer = MedicalTriageAnalyzer()
        medical_assessment = await medical_analyzer.analyze_symptoms(transcribed_text)
        
        # Clinic finding
        from services.clinic_finder import ClinicFinder
        clinic_finder = ClinicFinder()
        emergency_level = medical_assessment.get('emergency_level', 'medium')
        clinics = await clinic_finder.get_recommended_clinics(latitude, longitude, emergency_level)
        
        # Send results
        await websocket.send_text(json.dumps({
            "type": "final_results",
            "transcribed_text": transcribed_text,
            "medical_assessment": medical_assessment,
            "nearby_clinics": clinics,
            "language": language
        }))
        
    except Exception as e:
        print(f"❌ Error: {e}")

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Health Desk Agent API - Multilingual Healthcare Triage",
        "status": "running", 
        "version": "1.0.0",
        "features": [
            "Real-time multilingual speech recognition",
            "AI-powered medical symptom analysis", 
            "Location-based clinic referrals",
            "Emergency level detection",
            "Support for 14 Indian languages"
        ],
        "endpoints": {
            "docs": "/docs",
            "redoc": "/redoc", 
            "websocket": "/ws/health-assessment",
            "health": "/health"
        }
    }

@app.get("/health")
async def health_check():
    """Comprehensive health check endpoint"""
    checks = {
        "api": "healthy",
        "websocket": "ready", 
        "timestamp": asyncio.get_event_loop().time()
    }
    
    # Check critical dependencies
    try:
        from services.local_whisper_asr import LocalWhisperASR
        checks["asr_service"] = "available"
    except ImportError:
        checks["asr_service"] = "unavailable"
        
    try:
        from services.symptom_analyzer import MedicalTriageAnalyzer
        checks["medical_analyzer"] = "available"
    except ImportError:
        checks["medical_analyzer"] = "unavailable"
        
    checks["groq_api"] = "loaded" if os.getenv('GROQ_API_KEY') else "missing"
    
    return checks

@app.get("/languages")
async def get_supported_languages():
    """Get all supported languages"""
    try:
        from services.local_whisper_asr import LocalWhisperASR
        asr_service = LocalWhisperASR()
        return {"supported_languages": asr_service.supported_languages}
    except:
        return {"supported_languages": {
            'en': 'english', 'hi': 'hindi', 'ta': 'tamil', 'te': 'telugu',
            'kn': 'kannada', 'ml': 'malayalam', 'mr': 'marathi', 'bn': 'bengali', 
            'gu': 'gujarati', 'pa': 'punjabi', 'or': 'odia', 'as': 'assamese',
            'ur': 'urdu', 'sa': 'sanskrit'
        }}

@app.on_event("startup")
async def startup_event():
    print("\n" + "="*60)
    print("🚀 HEALTH DESK AGENT - STARTING UP")
    print("="*60)
    
    # Check environment
    groq_key = os.getenv('GROQ_API_KEY')
    print(f"🔑 GROQ_API_KEY: {'✅ LOADED' if groq_key else '❌ MISSING'}")
    
    # Check services using the package
    from services import get_service_status, are_services_ready
    
    services_status = get_service_status()
    for service_name, info in services_status.items():
        status = "✅ AVAILABLE" if info['available'] else "❌ UNAVAILABLE"
        print(f"🛠️  {service_name.upper()}: {status}")
    
    all_ready = are_services_ready()
    print(f"\n📊 ALL SERVICES READY: {'✅ YES' if all_ready else '❌ NO'}")
    
    print(f"\n🌐 Server: http://localhost:8000")
    print(f"📚 Docs: http://localhost:8000/docs") 
    print(f"🔧 Health: http://localhost:8000/health")
    print("="*60)
    print("✅ STARTUP COMPLETE - READY FOR REQUESTS")
    print("="*60 + "\n")
    
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)