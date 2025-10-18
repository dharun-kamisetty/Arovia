"""
Health Desk Agent Services Package

This package contains all the core services for the healthcare triage system:
- Speech recognition (ASR)
- Medical symptom analysis  
- Clinic finding and recommendations
"""

__version__ = "1.0.0"
__author__ = "Health Desk Agent Team"
__description__ = "Core services for multilingual healthcare triage system"

# Import key classes for easier access
from .local_whisper_asr import LocalWhisperASR
from .realtime_asr import RealtimeASR
from .symptom_analyzer import MedicalTriageAnalyzer
from .clinic_finder import ClinicFinder

# Service availability flags
try:
    from .local_whisper_asr import LocalWhisperASR
    ASR_AVAILABLE = True
except ImportError:
    ASR_AVAILABLE = False

try:
    from .symptom_analyzer import MedicalTriageAnalyzer
    MEDICAL_ANALYZER_AVAILABLE = True
except ImportError:
    MEDICAL_ANALYZER_AVAILABLE = False

try:
    from .clinic_finder import ClinicFinder
    CLINIC_FINDER_AVAILABLE = True
except ImportError:
    CLINIC_FINDER_AVAILABLE = False

# Service information
SERVICES_INFO = {
    "asr": {
        "available": ASR_AVAILABLE,
        "class": "LocalWhisperASR",
        "description": "Multilingual speech recognition using Whisper"
    },
    "medical_analyzer": {
        "available": MEDICAL_ANALYZER_AVAILABLE, 
        "class": "MedicalTriageAnalyzer",
        "description": "AI-powered symptom analysis and triage"
    },
    "clinic_finder": {
        "available": CLINIC_FINDER_AVAILABLE,
        "class": "ClinicFinder", 
        "description": "Location-based healthcare facility recommendations"
    }
}

def get_service_status():
    """Get status of all services"""
    return SERVICES_INFO

def are_services_ready():
    """Check if all core services are available"""
    return all([
        ASR_AVAILABLE,
        MEDICAL_ANALYZER_AVAILABLE,
        CLINIC_FINDER_AVAILABLE
    ])

# Export public interface
__all__ = [
    'LocalWhisperASR',
    'RealtimeASR', 
    'MedicalTriageAnalyzer',
    'ClinicFinder',
    'get_service_status',
    'are_services_ready',
    'SERVICES_INFO'
]