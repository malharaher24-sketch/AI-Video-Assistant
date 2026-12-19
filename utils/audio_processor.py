import os
import time
import requests
import streamlit as st
from pydub import AudioSegment

def get_youtube_transcript(url: str) -> str:
    """Fetches YouTube transcript via Supadata API (bypasses cloud IP blocks)."""
    api_key = st.secrets.get("SUPADATA_API_KEY") or os.getenv("SUPADATA_API_KEY")
    if not api_key:
        raise ValueError("Missing SUPADATA_API_KEY in Streamlit Secrets.")

    headers = {"x-api-key": api_key}
    endpoint = "https://api.supadata.ai/v1/transcript"

    response = requests.get(
        endpoint,
        params={"url": url, "text": "true"},
        headers=headers,
        timeout=30,
    )

    if response.status_code == 202:
        # Async job for longer videos (>20 min) or AI-generated transcripts
        job_id = response.json().get("jobId")
        for _ in range(30):
            time.sleep(2)
            poll = requests.get(f"{endpoint}/{job_id}", headers=headers, timeout=30)
            poll_data = poll.json()
            if poll_data.get("status") == "completed":
                return poll_data.get("content", "")
            elif poll_data.get("status") == "failed":
                raise RuntimeError(f"Supadata job failed: {poll_data}")
        raise TimeoutError("Timed out waiting for transcript generation.")

    if response.status_code != 200:
        raise RuntimeError(f"Transcript API error ({response.status_code}): {response.text}")

    data = response.json()
    content = data.get("content", "")
    if not content:
        raise ValueError("No transcript returned for this video.")
    return content


def convert_to_wav(input_path: str) -> str:
    """Convert any audio/video file to WAV format using pydub."""
    output_path = os.path.splitext(input_path)[0] + "_converted.wav"
    audio = AudioSegment.from_file(input_path)
    audio = audio.set_channels(1).set_frame_rate(16000)
    audio.export(output_path, format="wav")
    return output_path


def chunk_audio(wav_path: str, chunk_minutes: int = 10) -> list:
    audio = AudioSegment.from_wav(wav_path)
    chunk_ms = chunk_minutes * 60 * 1000
    chunks = []
    for i, start in enumerate(range(0, len(audio), chunk_ms)):
        chunk = audio[start : start + chunk_ms]
        chunk_path = f"{wav_path}_chunk_{i}.wav"
        chunk.export(chunk_path, format="wav")
        chunks.append(chunk_path)
    return chunks


def process_input(source: str) -> list:
    print("Detected local file. Converting to WAV...")
    wav_path = convert_to_wav(source)
    print("Chunking audio...")
    chunks = chunk_audio(wav_path)
    print(f"Audio ready — {len(chunks)} chunk(s) created.")
    return chunks







