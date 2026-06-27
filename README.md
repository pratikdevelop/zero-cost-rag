``markdown
# 🤖 Agentic RAG with Groq & Docker TEI

An intelligent, 100% free-tier Retrieval-Augmented Generation (RAG) system built with Agno, leveraging Groq (Llama 3.3) for blazing-fast inference and a locally containerized Hugging Face Text Embeddings Inference (TEI) server for processing.

## ✨ Features

- **🧠 Dynamic Knowledge Base**: Load multiple URLs into a persistent local vector database.
- **🔍 Intelligent Local Retrieval**: High-performance semantic search using open-source Hugging Face embeddings running locally via Docker.
- **💬 Conversational Interface**: Streamlit-based chat UI for streaming real-time responses.
- **📊 Observable AI**: Fully integrated with Arize Phoenix for trace telemetry, monitoring, and debugging.
- **⚡ Zero API Cost Vectors**: Uses LanceDB paired with your own containerized embedding microservice.

## 🏗️ Architecture


```

┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│    Web URLs     │───▶ │  Knowledge Base  │───▶ │    Vector DB    │
│   (Sources)     │     │   (URL Content)  │     │   (LanceDB)     │
└─────────────────┘     └──────────────────┘     └─────────────────┘
│                        │
▼                        ▼
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   User Query    │───▶ │   Agno Agent     │◀───│   Embeddings    │
└─────────────────┘     │   (Groq LLM)     │     │  (Docker TEI)   │
└──────────────────┘     └─────────────────┘
│
▼
┌──────────────────┐
│   RAG Response   │
│   (Generated)    │
└──────────────────┘

```

## 🚀 Quick Start

### Prerequisites

- Python 3.12+ (managed via `uv`)
- Docker Desktop installed and running
- Groq API Key (Free Tier)
- Arize Phoenix API key (optional, for observability)

### Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone [https://github.com/Arindam200/awesome-ai-apps.git](https://github.com/Arindam200/awesome-ai-apps.git)
   cd rag_apps/agentic_rag

```

2. **Spin up the Local Embedding Container (Hugging Face TEI)**:
Run the optimized inference server on your machine (Port 8080):
*For Linux/macOS/Git Bash:*
```bash
docker run -d -p 8080:80 -v "$(pwd)/data:/data" --name embedding-api ghcr.io/huggingface/text-embeddings-inference:cpu-1.5 --model-id BAAI/bge-large-en-v1.5

```


*For Windows PowerShell:*
```powershell
docker run -d -p 8080:80 -v "${PWD}/data:/data" --name embedding-api ghcr.io/huggingface/text-embeddings-inference:cpu-1.5 --model-id BAAI/bge-large-en-v1.5

```


3. **Install Python dependencies**:
```bash
uv pip install huggingface-hub --project .
uv sync

```


4. **Set up environment variables**:
Create a `.env` file in your root folder:
```env
GROQ_API_KEY=your_groq_api_key_here
ARIZE_PHOENIX_API_KEY=your_phoenix_api_key_here  # Optional

```


5. **Run the application**:
```bash
uv run streamlit run main.py

```



## 📚 Usage Guide

### Step 1: Add URLs to Knowledge Base

1. In the sidebar, paste URLs containing the context you want to query.
2. Click the **➕** button to add extra input rows dynamically.

### Step 2: Load Knowledge Base

1. Click **"Load Knowledge Base"** to trigger the background processing.
2. The local TEI Docker container will safely chunk and embed the pages into LanceDB.

### Step 3: Ask Questions

1. Type a query into the chat input bar.
2. The Agno Agent fetches structural vector data from LanceDB and prompts Groq to stream your answer in real-time.

## 🔧 Configuration

### Vector Database Settings

```python
vector_db=LanceDb(
    table_name="mcp-docs-knowledge-base",
    uri="tmp/lancedb",
    search_type=SearchType.vector,
    embedder=HuggingfaceCustomEmbedder(
        id="BAAI/bge-large-en-v1.5",
        dimensions=1024,
        endpoint_url="http://localhost:8080/v1"
    )
)

```

### Model Configuration

```python
model=Groq(id="llama-3.3-70b-versatile")

```

## 📊 Observability with Arize Phoenix

Traces are automatically collected and securely emitted using OpenTelemetry instrumentation:

* **Request Tracing**: Deep dive into individual Agent thought cycles and token streams.
* **Performance Monitoring**: Measure local embedding generation latency versus Groq inference timing.

## 🔒 Security & Privacy

* **Local Vector Hosting**: Embedding vectors and content pieces remain isolated inside `tmp/lancedb` and your running Docker memory workspace.
* **Zero Closed-Source API Costs**: No payment pipelines or token limits forced by proprietary vendor platforms.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues, feature requests, or pull requests.

## 📜 License

This project is licensed under the MIT License - see the LICENSE file for details.

```