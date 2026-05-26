import subprocess
import streamlit as st
import whisper
import os
from whisper.tokenizer import LANGUAGES
from translator import translate_text,translate_timestamps

# progress = st.progress(0)
# status = st.empty()
def extract_audio(video_path: str, audio_path: str = "temp_audio.wav") -> str:
    if os.path.exists(audio_path):
        os.remove(audio_path)

    command = [
        "ffmpeg",
        "-y",                 # overwrite output
        "-i", video_path,     # input video
        "-vn",                # no video
        "-ac", "1",           # mono
        "-ar", "16000",       # 16kHz (Whisper requirement)
        "-acodec", "pcm_s16le",
        audio_path
    ]

    subprocess.run(command, check=True)
    # progress.progress(20)
    return audio_path
'''def extract_audio(video_path:str,audio_path:str="temp_audio.wav")->str:
    if os.path.exists(audio_path):
        os.remove(audio_path)

        command=[
            "ffmpeg",
            "-i", video_path,
            "-q:a", "0",
            "-map", "a",
            audio_path,
            "-y"
        ]
        subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,check=True)
    return audio_path'''
def transcribe_audio(audio_path:str,model_size:str="medium")->str:
    model=whisper.load_model(model_size)
    # progress.progress(50)
    result=model.transcribe(audio_path,task="translate")
    transcript= result["text"]
    # progress.progress(75)
    language=result["language"]
    language_name = LANGUAGES[language]

    if language_name != "english":
        transcript=translate_text(transcript, target_lang=language)
          # Change "hi" to your target lang
    
    segments = result["segments"]

    timestamped_text = []
    
    for seg in segments:
        start = seg["start"]
        end = seg["end"]
        text = seg["text"]

        line = f"{start:.2f}s - {end:.2f}s : {text}"
        timestamped_text.append(line)
    if language_name != "english":
        
        timestamped_text=translate_timestamps(timestamped_text, target=language)
    # progress.progress(100)
    # progress.empty()
    # status.empty()

    # print(transcript)
    return transcript,language_name,timestamped_text