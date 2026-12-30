from dotenv import load_dotenv

load_dotenv()

from utils.audio_processor import process_input, get_youtube_transcript
from core.transcriber import transcribe_all
from core.analyzer import analyze_transcript
from core.rag_engine import build_rag_chain


def run_pipeline(source: str, language: str = "english") -> dict:
    print("Starting AI Video Assistant...", flush=True)

    if source.startswith(("http://", "https://")):
        print("Fetching YouTube transcript...", flush=True)
        transcript = get_youtube_transcript(source)
    else:
        print("Processing uploaded audio/video...", flush=True)
        chunks = process_input(source)
        transcript = transcribe_all(chunks, language)

    if not transcript or not transcript.strip():
        raise ValueError("Could not generate a valid transcript.")

    print(
        f"Transcript generated: {len(transcript)} characters",
        flush=True,
    )

    print("Generating title, summary and insights...", flush=True)
    analysis = analyze_transcript(transcript)

    print("Building knowledge base...", flush=True)
    rag_chain = build_rag_chain(transcript)

    print("Knowledge base completed.", flush=True)
    print("Pipeline completed successfully.", flush=True)

    return {
        "title": analysis["title"],
        "transcript": transcript,
        "summary": analysis["summary"],
        "action_items": analysis["action_items"],
        "key_decisions": analysis["key_decisions"],
        "open_questions": analysis["open_questions"],
        "rag_chain": rag_chain,
    }
