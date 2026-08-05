# 🎥 AI Video Assistant
<div align="center">

### 🚀 AI-Powered Video Meeting Intelligence Platform

Transcribe videos • Generate AI summaries • Extract action items • Build a knowledge base • Chat with your videos using Retrieval-Augmented Generation (RAG)

![Python](https://img.shields.io/badge/Python-3.11-blue?style=for-the-badge&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-Web%20App-red?style=for-the-badge&logo=streamlit)
![LangChain](https://img.shields.io/badge/LangChain-RAG-green?style=for-the-badge)
![Whisper](https://img.shields.io/badge/OpenAI-Whisper-black?style=for-the-badge)
![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector%20Database-purple?style=for-the-badge)
![Mistral AI](https://img.shields.io/badge/Mistral-AI-orange?style=for-the-badge)

</div>

---

# 📌 Overview

AI Video Assistant is an end-to-end AI application that transforms long-form videos into structured, searchable knowledge.

The application automatically downloads or accepts uploaded videos, converts speech into text, summarizes the content using Large Language Models, extracts important meeting insights, and enables users to ask natural language questions about the transcript using Retrieval-Augmented Generation (RAG).

This project demonstrates practical applications of modern Generative AI technologies including speech recognition, vector databases, embeddings, semantic search, and conversational AI.

---

# ✨ Features

✅ Accept YouTube URLs

✅ Upload local audio/video files

✅ Automatic speech transcription using Whisper

✅ AI-generated meeting summaries

✅ Extract Action Items

✅ Extract Key Decisions

✅ Detect Open Questions

✅ Retrieval-Augmented Generation (RAG)

✅ Chat with the transcript

✅ Download transcript

✅ Download summary report

✅ Modern Streamlit Interface

---

# 🏗️ System Architecture

```
                 YouTube URL / Video Upload
                           │
                           ▼
               yt-dlp / File Upload
                           │
                           ▼
               Audio Extraction (FFmpeg)
                           │
                           ▼
                  Audio Chunking
                           │
                           ▼
             Whisper Speech-to-Text Model
                           │
                           ▼
                  Complete Transcript
                           │
        ┌──────────────────┴──────────────────┐
        ▼                                     ▼
 Mistral AI                         Chroma Vector Database
 Summary Generation                     + Embeddings
        │                                     │
        ▼                                     ▼
 Action Items                     Retrieval-Augmented
 Key Decisions                     Question Answering
 Open Questions                         (RAG)
        │                                     │
        └───────────────┬─────────────────────┘
                        ▼
                 Streamlit Web App
```

---

# 📸 Application Preview


### Home Page

<img width="1463" height="877" alt="image" src="https://github.com/user-attachments/assets/beef30d1-64b0-4f73-b0b3-6a636579bada" />


### Summary Dashboard

<img width="2560" height="1533" alt="image" src="https://github.com/user-attachments/assets/b5053241-73dd-46d4-b678-562659006d0d" />


### Chat Interface

<img width="1468" height="877" alt="image" src="https://github.com/user-attachments/assets/f7744c3a-9d18-4eee-8012-80c334232f30" /> 


### Transcription of complete video

<img width="1462" height="877" alt="image" src="https://github.com/user-attachments/assets/2b7965fa-c73b-48b0-94da-920600e17863" />



---

# 🛠️ Tech Stack

## Programming Language

- Python

---

## Frontend

- Streamlit

---

## Speech Recognition

- OpenAI Whisper

---

## Large Language Model

- Mistral AI

---

## RAG Framework

- LangChain

---

## Embedding Model

- all-MiniLM-L6-v2

---

## Vector Database

- ChromaDB

---

## Audio Processing

- yt-dlp
- FFmpeg
- Pydub

---

## Environment Management

- Python Virtual Environment (.venv)

---

# 📂 Project Structure

```
AI-Video-Assistant/

│
├── app.py
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── core/
│   ├── extractor.py
│   ├── rag_engine.py
│   ├── summarize.py
│   ├── transcriber.py
│   └── vector_store.py
│
├── utils/
│   └── audio_processor.py
│
├── downloads/
│
└── vector_db/
```

---

# ⚙️ Installation

## Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/AI-Video-Assistant.git
```

---

## Navigate

```bash
cd AI-Video-Assistant
```

---

## Create Virtual Environment

```bash
python -m venv .venv
```

---

## Activate

### macOS/Linux

```bash
source .venv/bin/activate
```

### Windows

```bash
.venv\Scripts\activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Create .env

```env
MISTRAL_API_KEY=YOUR_API_KEY
```

---

## Run

```bash
streamlit run app.py
```

---

# 💡 Workflow

1. User provides a YouTube URL or uploads a local video.

2. yt-dlp downloads the audio.

3. FFmpeg converts the audio into WAV.

4. Audio is divided into smaller chunks.

5. Whisper transcribes each chunk.

6. Transcript is generated.

7. Mistral AI generates

- Summary
- Action Items
- Key Decisions
- Open Questions

8. Transcript is split into chunks.

9. Embeddings are generated.

10. ChromaDB stores the embeddings.

11. LangChain retrieves relevant transcript chunks.

12. Mistral AI answers user questions using Retrieval-Augmented Generation.

---

# 🎯 Learning Outcomes

This project helped me gain hands-on experience with:

- Large Language Models (LLMs)
- Retrieval-Augmented Generation (RAG)
- Prompt Engineering
- Vector Databases
- Semantic Search
- Speech-to-Text Systems
- LangChain Pipelines
- AI-powered Web Applications
- Streamlit Development
- API Integration
- Embedding Models

---

# 🚀 Future Improvements

- Speaker Diarization
- Multi-language Support
- PDF Report Generation
- Authentication System
- Cloud Deployment
- Video Timestamp Navigation
- Better Chat UI
- Streaming Responses
- Docker Support
- Database Integration

---

# 🤝 Contributing

Contributions, issues, and feature requests are welcome.

Feel free to fork this repository and submit pull requests.

---

## Acknowledgements

This project was built as a learning project inspired by publicly available educational resources and further customized with additional features, UI improvements, and integrations to deepen my understanding of AI application development.

---

# 👨‍💻 Author

**Malhar Rajesh Aher**

B.Tech CSE (Artificial Intelligence & Machine Learning)

Pimpri Chinchwad College of Engineering (PCCOE)

GitHub: https://github.com/malharaher24-sketch

LinkedIn: https://www.linkedin.com/in/malhar-aher-1978aa383?utm_source=share_via&utm_content=profile&utm_medium=member_ios

---

⭐ If you found this project useful, consider giving it a star!
