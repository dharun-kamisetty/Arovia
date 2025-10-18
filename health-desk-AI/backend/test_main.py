import pytest
import json
import asyncio
import base64
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock

# Make sure the app can be imported
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from main import app

@pytest.fixture(scope="module")
def client():
    """Create a TestClient instance for the app."""
    with TestClient(app) as c:
        yield c

def test_root_endpoint(client):
    """Test the root endpoint '/'."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Health Desk Agent API - Multilingual Healthcare Triage"
    assert data["status"] == "running"

def test_health_check_endpoint(client):
    """Test the health check endpoint '/health'."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["api"] == "healthy"
    assert "asr_service" in data
    assert "medical_analyzer" in data

def test_get_supported_languages(client):
    """Test the languages endpoint '/languages'."""
    response = client.get("/languages")
    assert response.status_code == 200
    data = response.json()
    assert "supported_languages" in data
    assert "en" in data["supported_languages"]
    assert "hi" in data["supported_languages"]

@pytest.mark.asyncio
@patch('main.RealtimeASR', new_callable=AsyncMock)
@patch('main.MedicalTriageAnalyzer', new_callable=AsyncMock)
@patch('main.ClinicFinder', new_callable=AsyncMock)
async def test_health_assessment_websocket(MockClinicFinder, MockMedicalAnalyzer, MockRealtimeASR):
    """
    Test the full WebSocket flow for '/ws/health-assessment'.
    This test mocks all external services (ASR, Analyzer, Clinic Finder)
    to focus on the WebSocket communication logic.
    """
    # --- 1. Mock Service Responses ---
    # Mock ASR to return a fixed transcription
    mock_asr_instance = MockRealtimeASR.return_value
    mock_asr_instance.process_realtime_audio.return_value = "I have a headache and fever"

    # Mock Medical Analyzer to return a sample assessment
    mock_analyzer_instance = MockMedicalAnalyzer.return_value
    mock_analyzer_instance.analyze_symptoms.return_value = {
        "identified_symptoms": ["headache", "fever"],
        "emergency_level": "medium",
        "urgency_score": 6
    }

    # Mock Clinic Finder to return sample clinics
    mock_clinic_instance = MockClinicFinder.return_value
    mock_clinic_instance.get_recommended_clinics.return_value = [
        {"name": "Test Clinic 1", "distance_km": 1.2}
    ]

    client = TestClient(app)
    with client.websocket_connect("/ws/health-assessment") as websocket:
        # --- 2. Send initial data (location and language) ---
        initial_data = {
            "latitude": 12.9716,
            "longitude": 77.5946,
            "language": "en"
        }
        websocket.send_text(json.dumps(initial_data))

        # --- 3. Receive 'ready' confirmation ---
        ready_message = websocket.receive_text()
        ready_data = json.loads(ready_message)
        assert ready_data["status"] == "ready"
        assert ready_data["message"] == "Start speaking in en..."

        # --- 4. Simulate audio stream and stop ---
        # The ASR is mocked, so we just need to send a stop message
        # to advance the flow. In a real scenario, you'd send audio chunks.
        websocket.send_text(json.dumps({"type": "stop_recording"}))

        # --- 5. Receive final results ---
        # The server should now process the (mocked) transcription and send final results.
        # We might get interim results first, so we loop until we get the final one.
        final_results_data = None
        for _ in range(5): # Timeout after 5 messages
            response = websocket.receive_text()
            data = json.loads(response)
            if data.get("type") == "final_results":
                final_results_data = data
                break
            # In this mocked test, we expect the ASR to finish instantly
            # and not send interim results, but this loop is good practice.

        # --- 6. Assert the final results are correct ---
        assert final_results_data is not None, "Did not receive final_results message"
        
        # Assert transcribed text
        assert final_results_data["transcribed_text"] == "I have a headache and fever"
        
        # Assert medical assessment from mock
        assessment = final_results_data["medical_assessment"]
        assert assessment["emergency_level"] == "medium"
        assert assessment["identified_symptoms"] == ["headache", "fever"]

        # Assert nearby clinics from mock
        clinics = final_results_data["nearby_clinics"]
        assert len(clinics) == 1
        assert clinics[0]["name"] == "Test Clinic 1"

    # --- 7. Verify that our mocks were called correctly ---
    mock_asr_instance.process_realtime_audio.assert_awaited_once()
    mock_analyzer_instance.analyze_symptoms.assert_awaited_once_with("I have a headache and fever")
    mock_clinic_instance.get_recommended_clinics.assert_awaited_once_with(
        12.9716, 77.5946, 'medium'
    )


if __name__ == "__main__":
    pytest.main()