import os
import time
import google.generativeai as genai
from typing import List, Dict

# Configure Gemini API
# The user will need to set the GEMINI_API_KEY environment variable on their server
genai.configure(api_key=os.environ.get("GEMINI_API_KEY", "DUMMY_KEY_FOR_LOCAL_TESTING"))

def load_knowledge_base() -> str:
    """Loads the Coach Metty system prompt from the text file."""
    kb_path = os.path.join(os.path.dirname(__file__), "coach_metty_knowledge_base.txt")
    with open(kb_path, "r", encoding="utf-8") as f:
        return f.read()

def upload_and_wait(video_path: str):
    """Uploads a video to the Gemini File API and waits for it to be processed."""
    print(f"Uploading {video_path} to Gemini...")
    video_file = genai.upload_file(path=video_path)
    
    # Videos need to be processed by Google before they can be analyzed
    print(f"Waiting for {video_file.name} to complete processing...")
    while video_file.state.name == "PROCESSING":
        print(".", end="", flush=True)
        time.sleep(2)
        video_file = genai.get_file(video_file.name)
    
    if video_file.state.name == "FAILED":
        raise ValueError(f"Gemini failed to process the video: {video_file.name}")
        
    print(f"\nProcessing complete for {video_path}")
    return video_file

def analyze_sequences(athlete_data: Dict, sequences: List[Dict]) -> List[str]:
    """
    Takes the athlete's intake data and a list of sequence dictionaries (each containing a video path and notes).
    Returns a list of 4 analysis text strings (one for each video).
    """
    
    # 1. Load the System Prompt (Coach Metty Brain)
    system_prompt = load_knowledge_base()
    
    # 2. Format the Athlete Intake Data
    athlete_context = f"""
    --- ATHLETE INTAKE DATA ---
    Name: {athlete_data.get('name', 'Unknown')}
    Age: {athlete_data.get('age', 'N/A')}
    Weight: {athlete_data.get('weight', 'N/A')}
    Goal: {athlete_data.get('goal', 'N/A')}
    
    Hitting Diagnostics:
    - Miss Tendency: {athlete_data.get('miss_tendency', 'N/A')}
    - Launch Angle: {athlete_data.get('launch_angle', 'N/A')}
    - Struggling Pitch: {athlete_data.get('struggling_pitch', 'N/A')}
    - Fastball Dropoff: {athlete_data.get('fastball_dropoff', 'N/A')}
    - Offspeed Dropoff: {athlete_data.get('offspeed_dropoff', 'N/A')}
    
    Pitching Diagnostics:
    - Pain Areas: {', '.join(athlete_data.get('pain_areas', []))}
    ---------------------------
    """

    # Initialize the Gemini 1.5 Pro model (best for complex video + reasoning)
    model = genai.GenerativeModel(
        model_name="gemini-1.5-pro",
        system_instruction=system_prompt
    )

    results = []

    # 3. Process each video sequence
    for i, seq in enumerate(sequences):
        video_path = seq.get("video_path")
        notes = seq.get("notes", "No notes provided by athlete.")
        
        # If testing locally without an API key, return dummy text
        if os.environ.get("GEMINI_API_KEY") is None or os.environ.get("GEMINI_API_KEY") == "DUMMY_KEY_FOR_LOCAL_TESTING":
            print(f"Skipping API call for Sequence {i+1} (No API Key). Generating dummy analysis.")
            dummy_analysis = f"COACH METTY ANALYSIS (SEQ {i+1}):\nThe athlete shows signs of COM drift here. {notes} To fix this, we need to ensure the pelvis remains stable and the intrinsic hand pathways are engaged. Funnel to heart center."
            results.append(dummy_analysis)
            continue
            
        try:
            # Upload video to Google
            gemini_video = upload_and_wait(video_path)
            
            # Construct the specific prompt for this sequence
            prompt = f"{athlete_context}\n\nPlease analyze this video sequence. The athlete provided the following notes: '{notes}'. Provide your analysis in 3-4 concise, highly technical sentences using our proprietary terminology."
            
            # Call the API
            print(f"Analyzing Sequence {i+1}...")
            response = model.generate_content([gemini_video, prompt])
            
            results.append(response.text.strip())
            
            # Clean up the file from Google's servers
            genai.delete_file(gemini_video.name)
            
        except Exception as e:
            print(f"Error analyzing sequence {i+1}: {e}")
            results.append(f"Analysis failed for this sequence: {str(e)}")

    return results

if __name__ == "__main__":
    # Simple local test
    print("AI Analyzer module loaded successfully.")
