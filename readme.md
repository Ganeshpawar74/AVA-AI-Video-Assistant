# 🎬 AVA — AI Video Assistant

> Transcribe · Summarise · Extract · Chat — all from a single YouTube URL or local file.

AVA is a local-first AI pipeline that turns any video or audio file into a structured knowledge base. Paste a YouTube link, pick a language, hit Run — and within minutes you have a title, a bullet-point summary, extracted action items, key decisions, open questions, and a conversational RAG interface to query the content.

---

## Table of Contents

1. [Why this project exists](#why-this-project-exists)
2. [What it does](#what-it-does)
3. [How it works — architecture](#how-it-works--architecture)
4. [Project structure](#project-structure)
5. [Tech stack](#tech-stack)
6. [Setup & installation](#setup--installation)
7. [Configuration — environment variables](#configuration--environment-variables)
8. [Running the app](#running-the-app)
9. [File-by-file breakdown](#file-by-file-breakdown)
10. [Pipeline stages in detail](#pipeline-stages-in-detail)
11. [Language support](#language-support)
12. [Known issues & fixes applied](#known-issues--fixes-applied)
13. [Roadmap](#roadmap)

---

## Why this project exists

Meeting recordings, YouTube lectures, and podcasts are dense with information — but rewatching a 90-minute video to find one decision is painful. AVA solves this by:

- **Transcribing** the audio automatically (locally via Whisper, or via Sarvam AI for Indian-language content)
- **Summarising** the content into scannable bullet points
- **Extracting** structured insights: action items, decisions, and open questions
- **Embedding** the transcript into a vector store so you can ask follow-up questions in natural language

Everything runs locally except the LLM calls (Mistral AI API) and optional Sarvam AI calls for Hinglish content. No data is stored in any cloud database.

---

## What it does

| Feature | Description |
|---|---|
| YouTube download | Paste any YouTube URL — `yt-dlp` downloads the best audio stream |
| Local file support | Drop in any `.mp4`, `.mp3`, `.wav`, `.m4a`, or similar format |
| Auto-chunking | Long audio is split into 10-minute chunks so Whisper never OOMs |
| Dual transcription | English → Whisper (local, free). Hinglish → Sarvam AI (API, translates to English) |
| Title generation | LLM generates a short professional title from the first 2000 chars of transcript |
| Map-reduce summary | Transcript is chunked → each chunk summarised → chunk summaries combined into final bullets |
| Action items | Extracts tasks, owners, and deadlines (or key takeaways for non-meeting content) |
| Key decisions | Extracts decisions made (or main concepts covered for lectures/videos) |
| Open questions | Extracts unresolved questions or follow-up topics |
| RAG chat | Full transcript is chunked, embedded with `all-MiniLM-L6-v2`, stored in ChromaDB, and retrieved for Q&A via Mistral |
| Streamlit UI | Four-tab interface: Summary · Transcript · Extractions · Chat |

---

## How it works — architecture

<img src="Architecture.png" alt="Architecture diagram" width="400" />

```
INPUT
  ├── YouTube URL  →  yt-dlp download
  └── Local file
           │
           ▼
    audio_processor.py
    ├── convert_to_wav()     pydub → 16 kHz mono WAV
    └── chunk_audio()        10-min WAV chunks → list[path]
           │
           ▼
    transcriber.py
    ├── language == "english"   →  Whisper (local model)
    └── language == "hinglish"  →  Sarvam AI API (25-s slices, translates to EN)
           │
           ▼
    Full transcript (one big string)
           │
     ┌─────┼──────────────────┐
     ▼     ▼                  ▼
summarize  extractor       vectorstore + rag_engine
.py        .py             .py
title      action_items    chunk → embed (MiniLM)
summary    key_decisions   → ChromaDB persist
           questions       → RAG chain (Mistral)
     │     │                  │
     └─────┴──────────────────┘
                 │
           st.session_state
                 │
           app.py  (Streamlit UI)
           ├── Summary tab
           ├── Transcript tab
           ├── Extractions tab
           └── Chat tab  ←→  ask_question(rag_chain, q)
```

All LLM calls go through **Mistral AI** (`mistral-small-latest`) via LangChain's `ChatMistralAI`. All embedding is done locally with **HuggingFace BGE** (`all-MiniLM-L6-v2`). The vector store persists to `./vector_db/` on disk via **ChromaDB**.

---

## Project structure

```
your_project/
│
├── app.py                    # Streamlit UI — entry point
│
├── core/                     # Business logic
│   ├── transcriber.py        # Whisper + Sarvam routing
│   ├── summarize.py          # Map-reduce summarisation + title
│   ├── extractor.py          # Action items, decisions, questions
│   ├── rag_engine.py         # RAG chain build + ask_question()
│   └── vectorstore.py        # ChromaDB build / load / retriever
│
├── utils/
│   └── audio_processor.py    # Download, convert, chunk audio
│
├── .streamlit/
│   └── config.toml           # fileWatcherType = "none"  ← kills torchvision spam
│
├── downloads/                # Auto-created — yt-dlp saves here
├── vector_db/                # Auto-created — ChromaDB persists here
│
├── .env                      # API keys (never commit this)
├── requirements.txt
└── README.md
```

---

## Tech stack

| Layer | Library | Why |
|---|---|---|
| UI | `streamlit` | Rapid Python-native web UI, handles state via `session_state` |
| Audio download | `yt-dlp` | Most reliable YouTube extractor, handles age-gated / live videos |
| Audio processing | `pydub` | Simple ffmpeg wrapper — convert, resample, chunk |
| Transcription (EN) | `openai-whisper` | Local, free, very accurate on English |
| Transcription (HI/Hinglish) | `sarvam-ai` REST API | Translates Indian language speech directly to English text |
| LLM | `langchain-mistralai` → Mistral AI | Fast, cheap, good instruction following for summarisation/extraction |
| Embeddings | `langchain-community` HuggingFaceBgeEmbeddings | Local embedding, no API cost, 384-dim vectors |
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2` | Small (80 MB), fast, strong semantic similarity |
| Vector store | `langchain-chroma` + ChromaDB | Persists to disk, simple Python API |
| LLM orchestration | `langchain-core` | Prompt templates, output parsers, LCEL chains |
| Text splitting | `langchain-text-splitters` | `RecursiveCharacterTextSplitter` for both summarisation and RAG chunks |
| Config | `python-dotenv` | Loads `.env` for API keys |

---

## Setup & installation

### Prerequisites

- Python 3.10 or 3.11 (3.12 not yet tested with all deps)
- `ffmpeg` installed system-wide (required by pydub and Whisper)
  - Windows: `choco install ffmpeg` or download from [ffmpeg.org](https://ffmpeg.org)
  - Mac: `brew install ffmpeg`
  - Linux: `sudo apt install ffmpeg`

### Install steps

```bash
# 1. Clone / unzip the project
cd your_project

# 2. Create a virtual environment
python -m venv .venv

# 3. Activate it
# Windows:
.venv\Scripts\activate
# Mac/Linux:
source .venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Copy the env template and fill in your keys
cp .env.example .env
```

### requirements.txt

```
streamlit
openai-whisper
yt-dlp
pydub
langchain-core
langchain-mistralai
langchain-community
langchain-chroma
langchain-text-splitters
sentence-transformers
chromadb
python-dotenv
requests
```

---

## Configuration — environment variables

Create a `.env` file in the project root:

```env
# Required — get from https://console.mistral.ai/
MISTRAL_API_KEY=your_mistral_api_key_here

# Required only if you use Hinglish transcription
# Get from https://dashboard.sarvam.ai/
SARVAM_API_KEY=your_sarvam_api_key_here

# Optional — controls which Whisper model to use
# Options: tiny, base, small (default), medium, large
# Larger = more accurate but slower and more RAM
WHISPER_MODEL=small

# Optional — override the Sarvam model
SARVAM_STT_MODEL=saaras:v2.5
```

**Where to get the keys:**

| Key | Where | Free tier? |
|---|---|---|
| `MISTRAL_API_KEY` | [console.mistral.ai](https://console.mistral.ai/) | Yes — generous free tier |
| `SARVAM_API_KEY` | [dashboard.sarvam.ai](https://dashboard.sarvam.ai/) | Yes — free tier available |

---

## Running the app

```bash
# Make sure your venv is activated and .env is filled
streamlit run app.py
```

The app opens at `http://localhost:8501`.

**First run note:** Whisper will download the model weights on first use (~240 MB for `small`). The `all-MiniLM-L6-v2` embedding model (~80 MB) is also downloaded on first use. Both are cached locally after that.

### Using the CLI (non-UI mode)

```bash
python main.py
# → Enter YouTube URL or local file path:
# → Language (english/hinglish):
```

The CLI runs the same pipeline and drops you into a terminal RAG chat loop at the end.

---

## File-by-file breakdown

### `app.py` — Streamlit UI

The main entry point when running with Streamlit. Responsibilities:

- Sets `TRANSFORMERS_NO_ADVISORY_WARNINGS=1` and `TOKENIZERS_PARALLELISM=false` before any imports to suppress noisy log warnings
- Defines all custom CSS (dark theme, custom fonts, chat bubbles, pipeline progress card)
- Manages `st.session_state` for: `pipeline_result`, `rag_chain`, `chat_history`, `processing`, `status`
- Renders the sidebar (URL input, language selector, Run button)
- Drives the pipeline with a live animated progress card (6 stages with step dots)
- Renders four tabs once the pipeline completes:
  - **Summary**: LLM-generated title + bullet summary + quick stats (word count, item counts)
  - **Transcript**: Scrollable full transcript + download button
  - **Extractions**: Action items (left column), key decisions (right column), open questions (left column)
  - **Chat**: Chat bubble UI → calls `ask_question(rag_chain, question)` on submit

---

### `utils/audio_processor.py`

Three pure functions, no state:

```python
download_youtube_audio(url)   # yt-dlp → saves to ./downloads/, returns path
convert_to_wav(input_path)    # pydub → 16 kHz mono WAV, returns new path
chunk_audio(wav_path, chunk_minutes=10)  # splits → list of WAV paths
```

`process_input(source)` is the public entry point — detects URL vs local path, routes through the above, returns `list[str]` of chunk paths.

**Why 16 kHz mono?** Whisper was trained on 16 kHz audio. Downsampling saves memory and speeds up inference without loss of transcription quality.

**Why 10-minute chunks?** Prevents Whisper from running out of memory on long videos. Each chunk is processed independently, then transcripts are concatenated.

---

### `core/transcriber.py`

Routes each chunk to the right engine:

```python
transcribe_chunk(chunk_path, language)
  └── "hinglish"  →  transcribe_chunk_sarvam()
  └── anything else →  transcribe_chunk_whisper()
```

**Whisper path:** Loads the model once into a module-level `_model` global (lazy, singleton). Calls `model.transcribe(path, task="transcribe")`.

**Sarvam path:** Sarvam's sync API rejects audio longer than 30 seconds, so `transcribe_chunk_sarvam()` further slices each 10-minute chunk into 25-second pieces, POSTs each to `https://api.sarvam.ai/speech-to-text-translate`, and joins the results. The `with_diarization: false` flag is set because we only need the transcript text, not speaker labels.

`transcribe_all(chunks, language)` iterates all chunks, prints progress, and returns one concatenated string.

---

### `core/summarize.py`

Two functions, both use **map-reduce**:

**`summarize(transcript)`**
1. Splits the transcript into 3000-char chunks (200-char overlap) with `RecursiveCharacterTextSplitter`
2. Runs `map_chain` (one LLM call per chunk) — "summarise this portion concisely"
3. Joins all chunk summaries
4. Runs `combined_chain` — "combine these partial summaries into one professional summary in bullet points"

This two-pass approach is necessary because the full transcript often exceeds the LLM's context window.

**`generate_title(transcript)`**
Single LLM call on the first 2000 characters of the transcript — fast and cheap.

Both chains use `RunnableLambda(lambda x: {"text": x})` to format the string input into the `{"text": ...}` dict the prompt template expects.

---

### `core/extractor.py`

Three independent LangChain chains built with `build_chain(system_prompt)`:

```python
extract_action_items(transcript)   # tasks/owners/deadlines OR key takeaways
extract_key_decisions(transcript)  # decisions OR main concepts covered
extract_questions(transcript)      # open questions OR topics to explore
```

Each prompt is **content-type aware**: it detects whether the source is a meeting/discussion or a video/lecture and extracts accordingly. This means the Extractions tab is useful for both meeting recordings and educational YouTube videos.

All chains return a plain string (formatted numbered list from the LLM).

---

### `core/vectorstore.py`

Handles embedding and storage:

```python
build_vector_store(transcript)  # split → embed → persist to ./vector_db/
load_vector_store()             # reload existing ChromaDB from disk
get_retriever(vector_store, k=4)  # similarity search, top-k chunks
```

**Chunking for RAG:** 500-char chunks with 50-char overlap (smaller than summarisation chunks for finer retrieval granularity).

**Embedding model:** `sentence-transformers/all-MiniLM-L6-v2` via `HuggingFaceBgeEmbeddings`. Runs on CPU. 384-dimensional vectors.

**Persistence:** ChromaDB saves to `./vector_db/` with collection name `meeting_transcript`. Each new `build_vector_store()` call overwrites this.

---

### `core/rag_engine.py`

Two public functions:

**`build_rag_chain(transcript)`** — builds everything from scratch:
1. Calls `build_vector_store(transcript)` to embed and persist
2. Gets a similarity retriever (`k=4` chunks)
3. Constructs the LCEL chain: `{context: retriever | format_docs, question: passthrough} | prompt | llm | StrOutputParser()`

**`ask_question(rag_chain, question)`** — calls `rag_chain.invoke(question)` and returns the answer string.

The system prompt instructs the LLM to answer **only from the provided transcript context** and to say "I could not find this information in the meeting transcript" if the answer isn't there. This prevents hallucination on out-of-scope questions.

---

### `main.py` — CLI entry point

Thin orchestrator that calls each module in order and prints results to the terminal, then enters a while loop for the RAG chat session. Useful for quick testing without the Streamlit UI.

---

### `.streamlit/config.toml`

```toml
[server]
fileWatcherType = "none"

[browser]
gatherUsageStats = false
```

`fileWatcherType = "none"` disables Streamlit's module file watcher. Without this, Streamlit scans all installed packages for changes — this triggers `transformers` to lazily import dozens of vision model processors, many of which depend on `torchvision`. Since `torchvision` isn't installed, you get hundreds of `ModuleNotFoundError: No module named 'torchvision'` lines in the console on every hot-reload. Setting this to `"none"` eliminates the spam entirely.

---

## Pipeline stages in detail

| Stage | File | Input | Output | LLM call? |
|---|---|---|---|---|
| 1. Download / read | `audio_processor.py` | URL or file path | WAV file path | No |
| 2. Chunk audio | `audio_processor.py` | WAV path | `list[str]` chunk paths | No |
| 3. Transcribe | `transcriber.py` | Chunk paths + language | Full transcript string | No (Whisper local / Sarvam API) |
| 4. Generate title | `summarize.py` | First 2k chars | Short title string | Yes — 1 call |
| 5. Summarise | `summarize.py` | Full transcript | Bullet summary string | Yes — N+1 calls (N chunks) |
| 6. Extract action items | `extractor.py` | Full transcript | Numbered list string | Yes — 1 call |
| 7. Extract decisions | `extractor.py` | Full transcript | Numbered list string | Yes — 1 call |
| 8. Extract questions | `extractor.py` | Full transcript | Numbered list string | Yes — 1 call |
| 9. Build vector store | `vectorstore.py` | Full transcript | ChromaDB on disk | No (local embedding) |
| 10. Build RAG chain | `rag_engine.py` | ChromaDB + LLM config | LangChain chain object | No (setup only) |
| 11. Answer questions | `rag_engine.py` | Question + chain | Answer string | Yes — 1 call per question |

**Total LLM calls for a typical run:** `1 (title) + ~3-5 (summarise chunks) + 1 (combine summary) + 3 (extractions) = ~8-10 calls`. With `mistral-small-latest` this costs a few cents at most.

---

## Language support

| Language | Engine | Notes |
|---|---|---|
| English | Whisper (local) | Free, runs offline, supports all Whisper model sizes |
| Hinglish | Sarvam AI API | Translates to English while transcribing. Requires `SARVAM_API_KEY`. Audio is sliced into ≤25s pieces before sending |
| Hindi | Sarvam AI API | Select "hinglish" in the UI — Sarvam handles pure Hindi as well |
| Other languages | Whisper (local) | Whisper supports 99 languages. Select "english" in the UI — Whisper will still transcribe in the source language (not translate). For translation, switch `task="translate"` in `transcribe_chunk_whisper()` |

---

## Known issues & fixes applied

| Issue | Root cause | Fix |
|---|---|---|
| `extract_action_items` returned function object instead of result | `action_items = extract_action_items` — missing `(transcript)` | Added `(transcript)` call in `main.py` |
| `summarize()` and `generate_title()` crashed | `RunnablePassthrough(lambda x: ...)` is invalid — `RunnablePassthrough` doesn't accept a transform | Replaced both with `RunnableLambda(lambda x: {"text": x})` in `summarize.py` |
| Embedding model failed to load | Model name `"all-MiniLM-L6-V2"` has wrong casing — HuggingFace Hub is case-sensitive | Fixed to `"all-MiniLM-L6-v2"` in `vectorstore.py` |
| `load_rag_chain()` crashed | `get_retriever()` called without required `vector_store` argument | Passed `vector_store` in `rag_engine.py` |
| Hundreds of `ModuleNotFoundError: torchvision` lines in console | Streamlit file watcher scans all packages → triggers `transformers` lazy imports → vision models need `torchvision` | Added `.streamlit/config.toml` with `fileWatcherType = "none"` |
| Extractions show "No items found" for lecture videos | Prompts were hardcoded for "meeting transcripts" — LLM correctly returned empty for non-meeting content | Rewrote prompts in `extractor.py` to detect content type and adapt |

---

## Roadmap

- [ ] Speaker diarisation — label who said what before summarising
- [ ] Timestamp links in transcript — click a summary bullet to jump to that moment in the video
- [ ] Export to PDF/Markdown — one-click export of full report
- [ ] Batch processing — queue multiple YouTube URLs
- [ ] Persistent chat history — save Q&A sessions per video
- [ ] OpenAI / Groq / Ollama adapter — swap out Mistral with any LangChain-compatible LLM
- [ ] Hindi/multilingual summarisation — keep summaries in the source language instead of English