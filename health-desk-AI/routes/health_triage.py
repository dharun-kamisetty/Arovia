# routes/health_triage.py
@app.post("/api/complete-health-assessment")
async def health_assessment_endpoint(
    audio_file: UploadFile = File(...),
    latitude: float = Form(...),
    longitude: float = Form(...)
):
    try:
        # Step 1: Speech to Text with AI4Bharat
        transcribed_text = await transcribe_with_ai4bharat(audio_file)
        
        # Step 2: Medical Analysis with Groq
        analyzer = MedicalTriageAnalyzer()
        medical_assessment = await analyzer.analyze_symptoms(transcribed_text)
        
        # Step 3: Find nearby clinics
        clinics = await find_nearby_healthcare_facilities(latitude, longitude)
        
        return JSONResponse({
            "status": "success",
            "transcribed_text": transcribed_text,
            "medical_assessment": medical_assessment,
            "nearby_clinics": clinics,
            "user_location": {"lat": latitude, "lng": longitude}
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    return {"message": "Health Desk Agent API", "status": "running"}