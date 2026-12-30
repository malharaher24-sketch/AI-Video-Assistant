import re

from core.llm import get_llm
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_text_splitters import RecursiveCharacterTextSplitter


CHUNK_SIZE = 12000
CHUNK_OVERLAP = 300

SECTIONS = [
    "TITLE",
    "SUMMARY",
    "ACTION_ITEMS",
    "KEY_DECISIONS",
    "OPEN_QUESTIONS",
]

ANALYSIS_PROMPT = """
You are an expert meeting and video analyst.

Analyze the transcript below. Return all five sections using EXACTLY
these headings, each on its own line:

[TITLE]
A short professional title, maximum 8 words.

[SUMMARY]
A concise but useful summary of the main topics and important details.

[ACTION_ITEMS]
List only tasks that someone actually agreed or was asked to do.
Include the owner and deadline if mentioned. Do not invent either.
If none exist, write: No action items found.

[KEY_DECISIONS]
List the important decisions explicitly made.
If none exist, write: No key decisions found.

[OPEN_QUESTIONS]
List unresolved questions or topics requiring follow-up.
If none exist, write: No open questions found.

Rules:
- Use only information in the transcript.
- Do not invent names, tasks, dates, or decisions.
- Keep the output clear and reasonably concise.
- Include every heading exactly as shown.
"""

CONSOLIDATION_PROMPT = """
You are an expert meeting analyst.

Combine the analysis sections from multiple transcript portions into
one accurate final report.

Return EXACTLY these headings, each on its own line:

[TITLE]
One professional title, maximum 8 words.

[SUMMARY]
One coherent summary. Remove repetition but retain important details.

[ACTION_ITEMS]
A deduplicated list of actual action items, with owners and deadlines
when available. Do not invent details.
If none exist, write: No action items found.

[KEY_DECISIONS]
A deduplicated list of decisions.
If none exist, write: No key decisions found.

[OPEN_QUESTIONS]
A deduplicated list of unresolved questions and follow-ups.
If none exist, write: No open questions found.

Use only the supplied analysis. Do not invent information.
"""


def split_transcript(transcript: str) -> list[str]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )
    return splitter.split_text(transcript)


def parse_sections(response: str) -> dict:
    result = {
        "title": "Untitled Video",
        "summary": "Summary could not be generated.",
        "action_items": "No action items found.",
        "key_decisions": "No key decisions found.",
        "open_questions": "No open questions found.",
    }

    pattern = re.compile(
        r"\[?(TITLE|SUMMARY|ACTION_ITEMS|KEY_DECISIONS|OPEN_QUESTIONS)\]?"
        r"\s*(.*?)(?=\n\s*\[?(?:TITLE|SUMMARY|ACTION_ITEMS|KEY_DECISIONS|OPEN_QUESTIONS)\]?\s*|\Z)",
        re.IGNORECASE | re.DOTALL,
    )

    key_map = {
        "TITLE": "title",
        "SUMMARY": "summary",
        "ACTION_ITEMS": "action_items",
        "KEY_DECISIONS": "key_decisions",
        "OPEN_QUESTIONS": "open_questions",
    }

    for match in pattern.finditer(response):
        section = match.group(1).upper()
        content = match.group(2).strip()

        if content:
            result[key_map[section]] = content

    return result


def analyze_transcript(transcript: str) -> dict:
    if not transcript or not transcript.strip():
        raise ValueError("Cannot analyze an empty transcript.")

    llm = get_llm(temperature=0.2)

    analysis_chain = (
        ChatPromptTemplate.from_messages([
            ("system", ANALYSIS_PROMPT),
            ("human", "{text}"),
        ])
        | llm
        | StrOutputParser()
    )

    consolidation_chain = (
        ChatPromptTemplate.from_messages([
            ("system", CONSOLIDATION_PROMPT),
            ("human", "{text}"),
        ])
        | llm
        | StrOutputParser()
    )

    chunks = split_transcript(transcript)
    chunk_results = []

    print(f"Analyzing transcript in {len(chunks)} chunk(s)...", flush=True)

    for index, chunk in enumerate(chunks, start=1):
        print(
            f"Analyzing transcript chunk {index}/{len(chunks)}...",
            flush=True,
        )
        response = analysis_chain.invoke({"text": chunk})
        chunk_results.append(response)

    if len(chunk_results) == 1:
        final_response = chunk_results[0]
    else:
        print("Combining analysis results...", flush=True)
        final_response = consolidation_chain.invoke({
            "text": "\n\n".join(chunk_results)
        })

    result = parse_sections(final_response)

    if result["summary"] == "Summary could not be generated.":
        raise RuntimeError(
            "The AI response could not be parsed. Please retry."
        )

    return result