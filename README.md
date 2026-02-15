# RAG System for Mojo Documentation

This project implements a local **Retrieval-Augmented Generation (RAG)** system using **Ollama** and **ChromaDB** to answer questions about the **Mojo programming language** based on its official documentation.

## Features

- **Local LLM**: Uses Ollama (Mistral/Llama2) for privacy and offline capability.
- **Local Embeddings**: Uses `nomic-embed-text` for creating vector embeddings.
- **Automated Data Collection**: Includes a Selenium-based scraper to download the latest Mojo documentation.
- **Interactive CLI**: Simple command-line interface for querying the knowledge base.

## Prerequisites

- **Python 3.8+**
- **Ollama**: Must be installed and running (`ollama serve`).

## Setup

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/Pranjal1804/rag_mojo.git
    cd rag_mojo
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Pull required Ollama models:**
    ```bash
    ollama pull mistral
    ollama pull nomic-embed-text
    ```

## Usage

### 1. Download Documentation
If you need to fetch the latest docs (already included in `data/docs` if you ran the scraper):
```bash
python3 scripts/download_docs.py
```

### 2. Process and Embed
Create the vector database from the downloaded documents. **Note:** This process runs in batches to be resource-efficient on local machines.
```bash
python3 scripts/process_and_embed.py
```
*Check `progress.log` to monitor the embedding progress.*

### 3. Run the RAG Application
Start the interactive chat loop:
```bash
python3 rag_app.py
```

Or ask a single question:
```bash
python3 rag_app.py "What is a struct in Mojo?"
```

## Project Structure

- `rag_app.py`: Main application script.
- `scripts/`: Helper scripts for data collection and processing.
- `data/`: Directory for storing raw docs and vector embeddings.
- `requirements.txt`: Python dependencies.
- `progress.log`: Log file for the embedding process.

## License

MIT
