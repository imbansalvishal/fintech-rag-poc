# RAG Proof of Concept (PoC)

This repository contains a simple yet robust Proof of Concept for a Retrieval-Augmented Generation (RAG) pipeline designed for financial document analysis. 

The pipeline ingests a financial document (PDF), processes it into chunks, creates semantic embeddings using Google's Generative AI, stores them in a local ChromaDB vector database, and uses a strict prompt template with a Gemini LLM to answer questions precisely based *only* on the provided document context.

## Features

*   **PDF Ingestion:** Uses `PyPDFLoader` to read financial compliance or guideline documents.
*   **Semantic Chunking:** Splits documents into manageable chunks with overlap to maintain context using `RecursiveCharacterTextSplitter`.
*   **Vector Database:** Utilizes a local `Chroma` database for fast and efficient similarity search.
*   **Google Gemini Integration:** 
    *   Embeddings: `gemini-embedding-001`
    *   LLM: `gemini-flash-latest`
*   **Strict Enterprise Prompting:** Designed to mitigate hallucinations by forcing the LLM to answer *only* from the retrieved context.
*   **Interactive CLI:** A simple command-line interface to ask questions against your loaded document.

## Prerequisites

1.  **Python 3.8+**
2.  A **Google Gemini API Key**. You can get one from Google AI Studio.

## Setup Instructions

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your-username/fintech-rag-poc.git
    cd fintech-rag-poc
    ```

2.  **Create and activate a virtual environment (recommended):**
    ```bash
    python -m venv venv
    
    # On Windows:
    venv\Scripts\activate
    # On macOS/Linux:
    source venv/bin/activate
    ```

3.  **Install the dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure Environment Variables:**
    Create a `.env` file in the root directory of the project and add your Google API Key:
    ```env
    GOOGLE_API_KEY=your_google_api_key_here
    ```

5.  **Add a Data Source:**
    Create a `data` folder in the root directory (if it doesn't exist) and place a sample PDF inside it.
    ```bash
    mkdir data
    # Copy your PDF into the data folder and rename it to relevant name and update in the code.
    ```

## Usage

Run the main pipeline script:

```bash
python rag_pipeline.py
```

The script will:
1. Load and chunk your PDF.
2. Generate embeddings and store them in the local `chroma_db` folder.
3. Initialize the RAG chain.
4. Open an interactive prompt where you can type your questions. Type `exit` to quit.

## Troubleshooting

*   **Missing API Key:** Ensure your `.env` file is in the root directory and contains a valid `GOOGLE_API_KEY`.
*   **Missing PDF:** The script will fail gracefully if `data/financial_compliance_guidelines.pdf` is not found. Ensure the file exists and is named correctly.
*   **Database Reset:** If you want to force re-indexing of your documents, the script currently deletes the existing `chroma_db` directory on every run to ensure fresh data.