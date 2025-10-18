import os
import json
import httpx

class MedicalTriageAnalyzer:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        self.base_url = "https://api.groq.com/openai/v1/chat/completions"
    
    async def analyze_symptoms(self, symptom_text: str):
        if not self.api_key:
            return self._get_fallback_response()
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "messages": [{
                "role": "user", 
                "content": f"""Analyze these health symptoms and provide JSON:

Patient: "{symptom_text}"

Respond with ONLY JSON:
{{
    "identified_symptoms": ["symptom1", "symptom2"],
    "emergency_level": "low/medium/high/critical", 
    "immediate_actions": ["action1", "action2"],
    "potential_risks": ["risk1", "risk2"],
    "urgency_score": 1-10,
    "requires_immediate_attention": true/false
}}"""
            }],
            "model": "llama3-70b-8192",
            "temperature": 0.1,
            "max_tokens": 500,
            "response_format": {"type": "json_object"}
        }
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(self.base_url, json=payload, headers=headers)
                if response.status_code == 200:
                    result = response.json()
                    return json.loads(result['choices'][0]['message']['content'])
                return self._get_fallback_response()
        except Exception:
            return self._get_fallback_response()
    
    def _get_fallback_response(self):
        return {
            "identified_symptoms": ["Symptoms analysis pending"],
            "emergency_level": "medium",
            "immediate_actions": ["Consult healthcare professional"],
            "potential_risks": ["Medical attention may be needed"],
            "urgency_score": 5,
            "requires_immediate_attention": False
        }