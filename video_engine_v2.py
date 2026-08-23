from moviepy import VideoFileClip, CompositeVideoClip, ImageClip
import os

def generate_composite(athlete_data: dict, ai_feedbacks: list, sequences: list, output_path="final_output.mp4"):
    """
    Takes 4 user videos and composites them onto a 1080x1920 background image.
    In a full production environment, the background image should be generated dynamically
    from an HTML template (using Playwright or ImgKit) to bake in the AI text and Athlete Name.
    
    For now, this engine uses MoviePy to resize and position the 4 videos onto the 2x2 grid.
    """
    
    # 1. Background Setup (1080x1920)
    # Ideally, we load a dynamically generated image. For this engine, we use a solid color
    # or a placeholder background if an image isn't available.
    bg_path = "template_background_rendered.png" 
    
    if os.path.exists(bg_path):
        bg_clip = ImageClip(bg_path)
    else:
        # Fallback: create a blank 1080x1920 black clip
        from moviepy import ColorClip
        bg_clip = ColorClip(size=(1080, 1920), color=(7, 10, 7)).with_duration(10) # 10 seconds default
        
    print("Background loaded.")

    # 2. Coordinates based on the final_video_template.html layout
    # Canvas is 1080 wide. Padding is 50px left/right. 
    # Gap between columns is 20px. 
    # Video Width = (1080 - 100 - 20) / 2 = 480px.
    # Video Aspect Ratio is 4:5 -> Height = 600px.
    
    video_w = 480
    video_h = 600
    
    col_1_x = 50
    col_2_x = 50 + 480 + 20 # 550
    
    # Y Coordinates (Header is 220px, Main padding is 20px, Title bar is ~48px)
    row_1_y = 220 + 20 + 48 # ~288
    row_2_y = row_1_y + 600 + 180 + 20 + 48 # Video + AI text box (180) + gap (20) + title bar (48)
    
    positions = [
        (col_1_x, row_1_y),
        (col_2_x, row_1_y),
        (col_1_x, row_2_y),
        (col_2_x, row_2_y)
    ]
    
    clips = [bg_clip]
    max_duration = 0
    
    # 3. Load and position the 4 user videos
    for i, seq in enumerate(sequences):
        if i >= 4:
            break
            
        vid_path = seq.get("video_path")
        if not os.path.exists(vid_path):
            print(f"Warning: Video not found at {vid_path}")
            continue
            
        print(f"Processing Video {i+1}...")
        try:
            v_clip = VideoFileClip(vid_path)
            
            # Track longest video so the final video doesn't cut off early
            if v_clip.duration > max_duration:
                max_duration = v_clip.duration
                
            # Resize (Crop to 4:5 ratio first to prevent stretching, then resize)
            # v_clip = v_clip.crop(x_center=v_clip.w/2, y_center=v_clip.h/2, width=v_clip.h*(4/5), height=v_clip.h)
            v_clip = v_clip.resized(width=video_w, height=video_h)
            
            # Position
            v_clip = v_clip.with_position(positions[i])
            clips.append(v_clip)
            
        except Exception as e:
            print(f"Error processing video {i+1}: {e}")

    # Set background to match longest video
    if max_duration > 0 and not os.path.exists(bg_path):
        clips[0] = clips[0].with_duration(max_duration)
    elif max_duration > 0:
        # If using a static image background, extend its duration
        clips[0] = clips[0].with_duration(max_duration)

    # 4. Composite and Export
    print(f"Compositing {len(clips)-1} videos onto background...")
    final_video = CompositeVideoClip(clips)
    
    print(f"Writing final file to {output_path}...")
    final_video.write_videofile(output_path, fps=30, codec="libx264", audio_codec="aac")
    
    print("Done!")
    return output_path

if __name__ == "__main__":
    print("Video Engine v2 Loaded.")
