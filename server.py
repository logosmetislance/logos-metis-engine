import os
from fastapi import FastAPI, UploadFile, Form, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import shutil
import uuid

# Import our custom modules (assuming they are in the same directory)
import ai_analyzer
import video_engine_v2 as video_engine
import email_service
from pydantic import BaseModel

class EmailRequest(BaseModel):
    recipient_email: str
    metty_suggestion: str

app = FastAPI(title="Logos Metis Backend API")

# Allow requests from Shopify frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this to the shopify domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "./temp_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

def process_submission(athlete_data: dict, sequences: list, output_email: str):
    """
    Background task that runs the AI analyzer and the Video Engine, then emails the result.
    """
    print(f"Starting background processing for {athlete_data['name']}...")
    
    # 1. Run the AI Analyzer (Gemini 1.5 Pro)
    ai_feedbacks = ai_analyzer.analyze_sequences(athlete_data, sequences)
    print("AI Analysis Complete.")
    
    # 2. Run the Video Engine to create the 1080x1920 composite
    final_video_path = video_engine.generate_composite(athlete_data, ai_feedbacks, sequences)
    print("Video Composite Complete.")
    
    # 3. Email Delivery
    email_service.send_video(output_email, final_video_path)
    print(f"Email sent to {output_email}. Pipeline complete.")
    
    # Cleanup temp files
    for seq in sequences:
        if os.path.exists(seq['video_path']):
            os.remove(seq['video_path'])

@app.post("/upload")
async def handle_upload(
    background_tasks: BackgroundTasks,
    name: str = Form(...),
    school: str = Form(...),
    age: str = Form(...),
    weight: str = Form(...),
    goal: str = Form(...),
    email: str = Form(...),
    
    # Intake Diagnostics (Hitting/Pitching)
    miss_tendency: str = Form(""),
    struggling_pitch: str = Form(""),
    pain_areas: str = Form(""), # Comma separated list from checkboxes
    
    # Videos and Notes
    video1: UploadFile = File(None),
    title1: str = Form(""),
    notes1: str = Form(""),
    
    video2: UploadFile = File(None),
    title2: str = Form(""),
    notes2: str = Form(""),
    
    video3: UploadFile = File(None),
    title3: str = Form(""),
    notes3: str = Form(""),
    
    video4: UploadFile = File(None),
    title4: str = Form(""),
    notes4: str = Form(""),
):
    """
    Receives the multipart form data from the frontend wizard.
    Saves files locally and hands off processing to a background thread.
    """
    
    athlete_data = {
        "name": name,
        "school": school,
        "age": age,
        "weight": weight,
        "goal": goal,
        "miss_tendency": miss_tendency,
        "struggling_pitch": struggling_pitch,
        "pain_areas": pain_areas.split(",") if pain_areas else []
    }
    
    sequences = []
    
    # Helper to save files
    def save_upload(file_obj: UploadFile, title: str, notes: str):
        if file_obj and file_obj.filename:
            file_ext = os.path.splitext(file_obj.filename)[1]
            temp_path = os.path.join(UPLOAD_DIR, f"{uuid.uuid4()}{file_ext}")
            with open(temp_path, "wb") as buffer:
                shutil.copyfileobj(file_obj.file, buffer)
            sequences.append({
                "video_path": temp_path,
                "title": title,
                "notes": notes
            })

    # Save all 4 videos
    save_upload(video1, title1, notes1)
    save_upload(video2, title2, notes2)
    save_upload(video3, title3, notes3)
    save_upload(video4, title4, notes4)
    
    # Queue the heavy lifting in the background so the user gets an immediate success response
    background_tasks.add_task(process_submission, athlete_data, sequences, email)
    
    return {"status": "success", "message": "Transmission received. Engine processing started."}

@app.post("/send-questionnaire-email")
async def send_questionnaire_email(background_tasks: BackgroundTasks, payload: EmailRequest):
    """
    Receives the AI suggestion from the frontend and queues an email to the athlete.
    """
    background_tasks.add_task(email_service.send_questionnaire_followup, payload.recipient_email, payload.metty_suggestion)
    return {"status": "success", "message": "Follow-up email queued."}

if __name__ == "__main__":
    import uvicorn
    # Run the server locally on port 8000
    uvicorn.run(app, host="0.0.0.0", port=8000)
