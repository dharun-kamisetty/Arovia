import React, { useState, useRef, useEffect } from 'react';

const RealTimeVoiceProcessor = ({ onResults, onProcessingChange, onInterimText, onError }) => {
  const [isRecording, setIsRecording] = useState(false);
  const [location, setLocation] = useState(null);
  const [websocket, setWebsocket] = useState(null);
  const [selectedLanguage, setSelectedLanguage] = useState('en');
  const audioContext = useRef(null);
  const streamRef = useRef(null);

  const supportedLanguages = [
    { code: 'en', name: 'English' },
    { code: 'hi', name: 'Hindi (हिन्दी)' },
    { code: 'ta', name: 'Tamil (தமிழ்)' },
    { code: 'te', name: 'Telugu (తెలుగు)' },
    { code: 'kn', name: 'Kannada (ಕನ್ನಡ)' },
    { code: 'ml', name: 'Malayalam (മലയാളം)' },
    { code: 'mr', name: 'Marathi (मराठी)' },
    { code: 'bn', name: 'Bengali (বাংলা)' },
    { code: 'gu', name: 'Gujarati (ગુજરાતી)' },
    { code: 'pa', name: 'Punjabi (ਪੰਜਾਬੀ)' },
    { code: 'or', name: 'Odia (ଓଡ଼ିଆ)' },
    { code: 'as', name: 'Assamese (অসমীয়া)' },
    { code: 'ur', name: 'Urdu (اردو)' }
  ];

  const initializeWebSocket = async (userLocation) => {
    try {
      const ws = new WebSocket('ws://localhost:8000/ws/health-assessment');
      
      ws.onopen = () => {
        console.log('WebSocket connected');
        // Send location AND language data
        ws.send(JSON.stringify({
          latitude: userLocation.latitude,
          longitude: userLocation.longitude,
          language: selectedLanguage
        }));
        startAudioRecording(ws);
      };
      
      ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        
        switch (data.type) {
          case 'interim_transcription':
            onInterimText(data.full_text);
            break;
          case 'final_results':
            onResults(data);
            onProcessingChange(false);
            setIsRecording(false);
            break;
          case 'error':
            console.error('WebSocket error:', data.message);
            if (onError) {
              onError('Server error: ' + data.message);
            }
            break;
          case 'status':
            console.log('Status:', data.message);
            break;
          default:
            console.log('WebSocket message:', data);
        }
      };
      
      ws.onerror = (error) => {
        console.error('WebSocket connection error:', error);
        if (onError) {
          onError('Cannot connect to server. Make sure the backend is running on port 8000.');
        }
        setIsRecording(false);
        onProcessingChange(false);
      };
      
      ws.onclose = (event) => {
        console.log('WebSocket disconnected:', event.code, event.reason);
        if (event.code !== 1000 && onError) {
          onError('Connection lost. Please try again.');
        }
        stopRecording();
      };
      
      setWebsocket(ws);
    } catch (error) {
      console.error('Failed to initialize WebSocket:', error);
      if (onError) {
        onError('Failed to setup connection: ' + error.message);
      }
    }
  };

  const startAudioRecording = async (ws) => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          sampleRate: 16000,
          channelCount: 1,
          sampleSize: 16,
          echoCancellation: true,
          noiseSuppression: true
        }
      });
      
      streamRef.current = stream;
      audioContext.current = new AudioContext({ sampleRate: 16000 });
      const source = audioContext.current.createMediaStreamSource(stream);
      
      const processor = audioContext.current.createScriptProcessor(4096, 1, 1);
      
      processor.onaudioprocess = (event) => {
        if (!isRecording) return;
        
        const audioData = event.inputBuffer.getChannel(0);
        const pcmData = floatTo16BitPCM(audioData);
        
        if (ws && ws.readyState === WebSocket.OPEN) {
          const audioBlob = new Blob([pcmData], { type: 'audio/wav' });
          convertBlobToBase64(audioBlob).then(base64 => {
            ws.send(JSON.stringify({
              type: 'audio_chunk',
              data: base64
            }));
          });
        }
      };
      
      source.connect(processor);
      processor.connect(audioContext.current.destination);
      
      setIsRecording(true);
      onProcessingChange(true);
      
    } catch (error) {
      console.error('Error starting audio recording:', error);
      if (onError) {
        onError('Microphone access denied. Please allow microphone permissions to use voice features.');
      }
      setIsRecording(false);
      onProcessingChange(false);
    }
  };

  const startRecording = async () => {
    try {
      const position = await new Promise((resolve, reject) => {
        navigator.geolocation.getCurrentPosition(resolve, reject, {
          enableHighAccuracy: true,
          timeout: 10000
        });
      });
      
      const userLocation = {
        latitude: position.coords.latitude,
        longitude: position.coords.longitude
      };
      
      setLocation(userLocation);
      await initializeWebSocket(userLocation);
      
    } catch (error) {
      console.error('Error getting location:', error);
      if (onError) {
        onError('Location access denied. Clinic referrals will not work, but you can continue.');
      }
      await initializeWebSocket({ latitude: 0, longitude: 0 });
    }
  };

  const stopRecording = () => {
    if (websocket && websocket.readyState === WebSocket.OPEN) {
      websocket.send(JSON.stringify({ type: 'stop_recording' }));
    }
    
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop());
    }
    
    if (audioContext.current && audioContext.current.state !== 'closed') {
      audioContext.current.close();
    }
    
    setIsRecording(false);
    onInterimText('');
  };

  const floatTo16BitPCM = (input) => {
    const output = new Int16Array(input.length);
    for (let i = 0; i < input.length; i++) {
      const s = Math.max(-1, Math.min(1, input[i]));
      output[i] = s < 0 ? s * 0x8000 : s * 0x7FFF;
    }
    return output;
  };

  const convertBlobToBase64 = (blob) => {
    return new Promise((resolve) => {
      const reader = new FileReader();
      reader.onload = () => {
        const base64 = reader.result.split(',')[1];
        resolve(base64);
      };
      reader.readAsDataURL(blob);
    });
  };

  useEffect(() => {
    return () => {
      if (websocket) websocket.close();
      stopRecording();
    };
  }, [websocket]);

  return (
    <div className="voice-processor">
      {/* Language Selector */}
      <div className="language-selector">
        <label>🌐 Select Language: </label>
        <select 
          value={selectedLanguage} 
          onChange={(e) => setSelectedLanguage(e.target.value)}
          disabled={isRecording}
          className="language-dropdown"
        >
          {supportedLanguages.map(lang => (
            <option key={lang.code} value={lang.code}>
              {lang.name}
            </option>
          ))}
        </select>
      </div>

      {/* Location Info */}
      <div className="location-info">
        {location ? (
          <p>📍 Location ready | 🎤 Real-time streaming active | 🌐 {selectedLanguage}</p>
        ) : (
          <p>Allow location access for clinic referrals</p>
        )}
      </div>
      
      {/* Record Button */}
      <button
        onClick={isRecording ? stopRecording : startRecording}
        className={`record-btn ${isRecording ? 'recording' : ''}`}
        disabled={!navigator.mediaDevices}
      >
        {isRecording ? '🔴 Stop Recording' : '🎤 Start Real-time Assessment'}
      </button>
      
      {/* Instructions */}
      <p className="instruction">
        {isRecording 
          ? `Speak about your symptoms naturally in ${supportedLanguages.find(l => l.code === selectedLanguage)?.name?.split(' ')[0]}...`
          : "Click start and describe your health symptoms"}
      </p>

      {/* Audio Visualizer */}
      {isRecording && (
        <div className="audio-visualizer">
          <div className="visualizer-bars">
            {[...Array(8)].map((_, i) => (
              <div
                key={i}
                className="visualizer-bar"
                style={{
                  height: `${Math.random() * 30 + 10}px`,
                  animationDelay: `${i * 0.1}s`
                }}
              ></div>
            ))}
          </div>
          <p>Live audio streaming active - Speaking in {selectedLanguage}</p>
        </div>
      )}
    </div>
  );
};

export default RealTimeVoiceProcessor;