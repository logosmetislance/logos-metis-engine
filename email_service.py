import os
import resend

# NOTE: For Google Drive integration in production, you will use the `google-api-python-client` library.
# You will need to create a Service Account in your Google Cloud Console and download the credentials.json file.

def upload_to_google_drive(video_path: str) -> str:
    """
    Uploads the final video to Google Drive and returns a shareable download link.
    """
    print(f"Uploading {video_path} to Google Drive...")
    
    # ---------------------------------------------------------
    # BLUE COLLAR CODER PLACEHOLDER:
    # In production, this block will authenticate with Google using your credentials.json,
    # upload the file, change the permissions to 'anyone with the link can view', 
    # and return the webViewLink.
    # ---------------------------------------------------------
    
    # Simulate upload delay
    import time
    time.sleep(2)
    
    # Simulated Google Drive Link
    mock_drive_link = "https://drive.google.com/file/d/mock_video_id_12345/view?usp=sharing"
    print(f"Upload complete! Link generated: {mock_drive_link}")
    
    return mock_drive_link


def send_delivery_email(recipient_email: str, athlete_name: str, video_link: str):
    """
    Sends a beautifully formatted HTML email to the athlete using the Resend API.
    """
    # 1. Provide your Resend API Key
    resend.api_key = os.environ.get("RESEND_API_KEY", "your_resend_api_key_here")
    
    # The Custom HTML Email Template (Zen Dojo Aesthetic)
    html_content = f"""
    <html>
      <body style="background-color: #070a07; color: #e0e0e0; font-family: 'Courier New', Courier, monospace; padding: 40px; text-align: center;">
        
        <div style="max-width: 600px; margin: 0 auto; background-color: rgba(0, 20, 0, 0.8); border: 1px solid #00ff66; padding: 40px; box-shadow: 0 0 25px rgba(0, 255, 100, 0.2);">
            
            <h2 style="color: #ffd700; text-transform: uppercase; letter-spacing: 2px;">Transmission Complete</h2>
            
            <p style="font-size: 1.1rem; line-height: 1.8; text-align: left;">
                {athlete_name}, your sequences have been processed by the forge. Coach Metty has completed the biomechanical analysis of your movements.
            </p>
            
            <p style="font-size: 1.1rem; line-height: 1.8; text-align: left;">
                Click the button below to view and download your final composite video.
            </p>

            <a href="{video_link}" style="display: inline-block; background-color: transparent; color: #00ff66; border: 2px solid #00ff66; padding: 15px 30px; margin: 30px 0; font-size: 1.2rem; font-weight: bold; text-decoration: none; text-transform: uppercase; letter-spacing: 1px;">
                Access Video
            </a>

            <p style="font-size: 1.1rem; line-height: 1.8; color: #ffd700; text-align: left;">
                <strong>Remember:</strong> Share your journey. Post your composite video to your social feeds and tag us. If you tag us, we may select your video for a full screen-recorded analysis and repost it on our account.
            </p>
            
            <div style="margin-top: 40px; padding-top: 30px; border-top: 1px dashed rgba(0, 255, 102, 0.3); text-align: left;">
                <p style="font-size: 1.3rem; color: #00ff66; font-weight: bold; margin: 0; letter-spacing: 2px; text-transform: uppercase;">Lance Miles</p>
                <p style="font-size: 1rem; color: #888; margin: 5px 0 0 0; text-transform: uppercase;">Founder, Logos Metis</p>
            </div>
            
        </div>
        
      </body>
    </html>
    """

    # 2. Build the Email Payload
    params = {
        "from": "Lance Miles | Logos Metis <lance@logosmetis.co>",
        "to": [recipient_email],
        "subject": "Your Coach Metty Biomechanical Analysis is Ready",
        "html": html_content,
    }

    # 3. Dispatch via Resend
    try:
        if resend.api_key == "your_resend_api_key_here":
             print("Skipping actual dispatch (No Resend API Key provided).")
             print(f"Mock email ready to send from lance@logosmetis.co to {recipient_email}")
        else:
             response = resend.Emails.send(params)
             print(f"Success! Delivery email officially sent to {recipient_email}")
             print(f"Resend ID: {response['id']}")
    except Exception as e:
        print(f"Error sending email via Resend: {e}")

# Main execution logic for testing
if __name__ == "__main__":
    test_video = "test_output.mp4"
    test_email = "athlete@example.com"
    test_name = "John Doe"
    
    # 1. Upload to Drive
    link = upload_to_google_drive(test_video)
    
    # 2. Email the Link
    send_delivery_email(test_email, test_name, link)
