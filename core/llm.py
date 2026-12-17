
import os

from langchain_ollama import ChatOllama
from langchain_google_genai import ChatGoogleGenerativeAI


def get_llm(temperature: float = 0.3):

    provider = os.getenv("LLM_PROVIDER", "ollama").lower()

    # Local development: Ollama + Gemma
    if provider == "ollama":
        return ChatOllama(
            model=os.getenv("OLLAMA_MODEL", "gemma3:4b"),
            temperature=temperature
        )

    # Cloud deployment: Google Gemini
    if provider == "gemini":

        if not os.getenv("GOOGLE_API_KEY"):
            raise RuntimeError(
                "GOOGLE_API_KEY is not configured."
            )

        return ChatGoogleGenerativeAI(
            model=os.getenv("GEMINI_MODEL", "gemini-3.8-flash"),
            temperature=temperature
        )

    raise ValueError(
        f"Unsupported LLM_PROVIDER: {provider}"
    )
