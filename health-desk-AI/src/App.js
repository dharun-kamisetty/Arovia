import React, { useState } from 'react';
import RealTimeVoiceProcessor from './components/RealTimeVoiceProcessor';
import ResultsDisplay from './components/ResultsDisplay';
import './App.css';

function App() {
  const [results, setResults] = useState(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [interimText, setInterimText] = useState('');
  const [error, setError] = useState(null);

  return (
    <div className="app">
      <header className="app-header">
        <div className="container">
          <h1>🏥 Health Desk Agent</h1>
          <p>Real-time multilingual healthcare triage</p>
        </div>
      </header>

      <main className="main-content">
        {/* Error Display */}
        {error && (
          <div className="error-message">
            <h3>⚠️ Connection Error</h3>
            <p>{error}</p>
            <button onClick={() => setError(null)}>Dismiss</button>
          </div>
        )}

        {/* Voice Processor Section */}
        <div className="voice-section">
          <RealTimeVoiceProcessor
            onResults={setResults}
            onProcessingChange={setIsProcessing}
            onInterimText={setInterimText}
            onError={setError}
          />
        </div>

        {/* Interim Transcription */}
        {interimText && (
          <div className="interim-transcript">
            <h3>Live Transcription:</h3>
            <p>{interimText}</p>
          </div>
        )}

        {/* Loading Indicator */}
        {isProcessing && !results && (
          <div className="loading">
            <div className="spinner"></div>
            <p>Analyzing your symptoms in real-time...</p>
          </div>
        )}

        {/* Results Display */}
        {results && <ResultsDisplay data={results} />}
      </main>
    </div>
  );
}

export default App;