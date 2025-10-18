import React, { useState } from 'react';

const ResultsDisplay = ({ data }) => {
  const [activeTab, setActiveTab] = useState('assessment');

  if (!data) return null;

  const { transcribed_text, medical_assessment, nearby_clinics, language } = data;

  const getEmergencyColor = (level) => {
    switch (level) {
      case 'critical': return 'emergency-critical';
      case 'high': return 'emergency-high';
      case 'medium': return 'emergency-medium';
      default: return 'emergency-low';
    }
  };

  const getEmergencyIcon = (level) => {
    switch (level) {
      case 'critical': return '🚨';
      case 'high': return '⚠️';
      case 'medium': return '🔶';
      default: return '✅';
    }
  };

  return (
    <div className="results-display">
      {/* Language Info */}
      {language && (
        <div className="language-info">
          <p>🌐 Processed in: {language.toUpperCase()}</p>
        </div>
      )}

      {/* Tab Navigation */}
      <div className="tabs">
        <button 
          className={activeTab === 'assessment' ? 'tab-active' : 'tab'}
          onClick={() => setActiveTab('assessment')}
        >
          Medical Assessment
        </button>
        <button 
          className={activeTab === 'clinics' ? 'tab-active' : 'tab'}
          onClick={() => setActiveTab('clinics')}
        >
          Nearby Clinics ({nearby_clinics?.length || 0})
        </button>
        <button 
          className={activeTab === 'transcript' ? 'tab-active' : 'tab'}
          onClick={() => setActiveTab('transcript')}
        >
          Transcript
        </button>
      </div>

      {/* Tab Content */}
      <div className="tab-content">
        {activeTab === 'assessment' && medical_assessment && (
          <div className="assessment-content">
            {/* Emergency Header */}
            <div className={`emergency-header ${getEmergencyColor(medical_assessment.emergency_level)}`}>
              <h3>
                {getEmergencyIcon(medical_assessment.emergency_level)} 
                {medical_assessment.emergency_level?.toUpperCase()} PRIORITY
              </h3>
              <p>Urgency Score: {medical_assessment.urgency_score}/10</p>
              {medical_assessment.requires_immediate_attention && (
                <p className="immediate-alert">🚑 REQUIRES IMMEDIATE ATTENTION</p>
              )}
            </div>

            {/* Assessment Grid */}
            <div className="assessment-grid">
              <div className="symptoms">
                <h4>🩺 Identified Symptoms</h4>
                <ul>
                  {medical_assessment.identified_symptoms?.map((symptom, index) => (
                    <li key={index}>• {symptom}</li>
                  ))}
                </ul>
              </div>

              <div className="actions">
                <h4>✅ Immediate Actions</h4>
                <ul>
                  {medical_assessment.immediate_actions?.map((action, index) => (
                    <li key={index}>✓ {action}</li>
                  ))}
                </ul>
              </div>
            </div>

            {/* Potential Risks */}
            {medical_assessment.potential_risks && (
              <div className="risks-warning">
                <h4>⚠️ Potential Risks</h4>
                <p>{medical_assessment.potential_risks.join(', ')}</p>
              </div>
            )}
          </div>
        )}

        {activeTab === 'clinics' && (
          <div className="clinics-list">
            {nearby_clinics && nearby_clinics.length > 0 ? (
              nearby_clinics.map((clinic, index) => (
                <div key={index} className="clinic-card">
                  <div className="clinic-info">
                    <h4>{clinic.name}</h4>
                    <div className="clinic-meta">
                      <span className={`clinic-type ${clinic.type}`}>
                        {clinic.type.toUpperCase()}
                      </span>
                      <span className="clinic-distance">📍 {clinic.distance_km} km away</span>
                      <span className="clinic-speciality">🩺 {clinic.speciality}</span>
                      {clinic.emergency_services && (
                        <span className="emergency-badge">🚑 Emergency</span>
                      )}
                    </div>
                    {clinic.address && (
                      <p className="clinic-address">{clinic.address}</p>
                    )}
                    {clinic.phone && clinic.phone !== 'Not available' && (
                      <p className="clinic-phone">📞 {clinic.phone}</p>
                    )}
                    {clinic.opening_hours && clinic.opening_hours !== 'Unknown' && (
                      <p className="clinic-hours">🕒 {clinic.opening_hours}</p>
                    )}
                  </div>
                  <button 
                    className="directions-btn"
                    onClick={() => window.open(
                      `https://maps.google.com/?q=${clinic.latitude},${clinic.longitude}`,
                      '_blank'
                    )}
                  >
                    Directions
                  </button>
                </div>
              ))
            ) : (
              <div className="no-clinics">
                <p>No clinics found in your area.</p>
                <p>Try online healthcare services or emergency helplines.</p>
              </div>
            )}
          </div>
        )}

        {activeTab === 'transcript' && (
          <div className="transcript">
            <h4>📝 Transcribed Conversation</h4>
            <p>{transcribed_text}</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default ResultsDisplay;