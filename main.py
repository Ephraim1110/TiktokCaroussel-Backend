from fastapi import FastAPI, UploadFile
from fastapi.responses import FileResponse
from moviepy.editor import ImageClip, concatenate_videoclips, TextClip, AudioFileClip
from gtts import gTTS
import requests
from io import BytesIO
import json
import uuid

app = FastAPI()

@app.post("/generate-video")
async def generate_video(json_file: UploadFile):
    data = json.load(json_file.file)
    clips = []

    for slide in data["slides"]:
        # Image
        response = requests.get(slide["image"])
        img_clip = ImageClip(BytesIO(response.content)).set_duration(slide["duration"])
        
        # TTS
        tts_file = f"{uuid.uuid4()}.mp3"
        tts = gTTS(slide["text"], lang='fr')
        tts.save(tts_file)
        audio_clip = AudioFileClip(tts_file)
        
        # Texte
        txt_clip = TextClip(slide["text"], fontsize=40, color='white').set_duration(slide["duration"]).set_position('center')
        
        # Combinaison
        video_clip = img_clip.set_audio(audio_clip).overlay(txt_clip)
        clips.append(video_clip)
    
    final_clip = concatenate_videoclips(clips)
    output_file = f"{uuid.uuid4()}.mp4"
    final_clip.write_videofile(output_file, fps=24)
    
    return FileResponse(output_file)
