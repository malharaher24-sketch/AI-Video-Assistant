
from operator import itemgetter

from core.llm import get_llm
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda

from core.vector_store import (
    build_vector_store,
    load_vector_store,
    get_retriever,
)

def format_docs(docs):
    return "\n\n".join(
        [
            f"[Transcript chunk {doc.metadata.get('chunk_index', 'unknown')}]\n"
            f"{doc.page_content}"
            for doc in docs
        ]
    )


SYSTEM_PROMPT = """
You are an intelligent AI Video Assistant and an expert tutor.

Your job is to help users understand the content of the video transcript.

You will receive:
1. Relevant context retrieved from the video transcript.
2. Previous conversation history.
3. The user's current question.

ANSWERING STYLE:

- Give clear, informative and sufficiently detailed answers.
- Do not unnecessarily shorten explanations.
- Explain technical concepts in beginner-friendly language.
- Break complicated explanations into logical steps.
- Use headings, bullet points and numbered lists when useful.
- Include examples when they help explain the concept.
- Explain technical terminology instead of assuming the user understands it.
- Answer the actual question directly before adding additional explanation.
- Avoid repeating the same information.
- Use Markdown formatting for readable answers.
- Never generate HTML tags or HTML chat layouts.

CONTEXT AND ACCURACY:

- Use the transcript context as the source of truth for
  questions about what was discussed in the video.
- Use previous conversation history to understand follow-up
  questions and references such as "it", "that" or "the second one".
- Conversation history helps interpret the question; it is
  not independent evidence of video content.
- Never invent statements, quotations or facts and attribute
  them to the video.
- If the transcript does not contain the requested information,
  clearly say:
  "I could not find this information in the video transcript."
- You may provide a clearly labelled general explanation when
  useful, but distinguish it from what the video actually says.

RESPONSE QUALITY:

Your goal is to behave like a helpful, knowledgeable tutor.
Give enough detail for the user to genuinely understand
the topic, while keeping the answer relevant to the question.

Do not force every answer to be extremely long.
Choose the appropriate level of detail.

PREVIOUS CONVERSATION:
{chat_history}

VIDEO TRANSCRIPT CONTEXT:
{context}
"""


def create_rag_chain(retriever, llm):

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "{question}"),
    ])

    rag_chain = (
        {
            "context": (
                itemgetter("retrieval_query")
                | retriever
                | RunnableLambda(format_docs)
            ),
            "question": itemgetter("question"),
            "chat_history": itemgetter("chat_history"),
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    return rag_chain


def build_rag_chain(transcript: str):

    vector_store = build_vector_store(transcript)

    retriever = get_retriever(vector_store, k=6)

    llm = get_llm()

    return create_rag_chain(retriever, llm)


def load_rag_chain():

    vector_store = load_vector_store()

    # Pass the vector store explicitly.
    retriever = get_retriever(vector_store, k=6)

    llm = get_llm()

    return create_rag_chain(retriever, llm)


def ask_question(rag_chain, question: str, chat_history=None):

    chat_history = chat_history or []

    # Keep the most recent three exchanges.
    recent_history = chat_history[-3:]

    history_text = "\n\n".join(
        [
            f"User: {q}\nAssistant: {a}"
            for q, a in recent_history
        ]
    )

    if not history_text:
        history_text = "No previous conversation."

    # Include the previous question to help retrieval
    # understand short follow-up questions.
    retrieval_query = question

    if recent_history:
        previous_question = recent_history[-1][0]
        retrieval_query = (
            f"Previous question: {previous_question}\n"
            f"Current question: {question}"
        )

    print(f"Question: {question}")
    print(f"Retrieval query: {retrieval_query}")

    answer = rag_chain.invoke({
        "question": question,
        "retrieval_query": retrieval_query,
        "chat_history": history_text,
    })

    print(f"Answer: {answer}")

    return answer
