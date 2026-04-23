# RAG Architecture Flow

This diagram illustrates how the Retrieval-Augmented Generation (RAG) pipeline works in this project. It is broken down into four main stages:

1. **Data Ingestion:** Loading and chunking the source PDF.
2. **Embedding & Storage:** Converting text chunks into vector embeddings and storing them in ChromaDB.
3. **User Query & Retrieval:** Processing the user's question, finding similar vectors in the database, and retrieving relevant text.
4. **Answer Generation:** Combining the user's question with the retrieved context in a strict prompt and passing it to the Gemini LLM for a precise answer.

```mermaid
graph TD
    subgraph Data Ingestion
        A[Financial PDF Document] -->|Read| B(PyPDFLoader)
        B -->|Extract| C[Raw Documents]
        C -->|Split| D(RecursiveCharacterTextSplitter)
        D -->|Divide into 1000-char parts| E[Text Chunks]
    end

    subgraph Embedding & Storage
        E -->|Convert text to vectors| F(Google Generative AI Embeddings)
        F -->|Store vectors & metadata| G[(Chroma Vector Database)]
    end

    subgraph User Query & Retrieval
        H[User Input Question] -->|Send| I(Embed User Query)
        I -->|Vectorized Query| J{Similarity Search}
        G -.->|Compare Vectors| J
        J -->|Return Top-3 Matches| K[Relevant Context Chunks]
    end

    subgraph Answer Generation
        K -->|Inject Context| L(Strict Prompt Template)
        H -->|Inject Question| L
        L -->|Combined Prompt| M(Google Gemini LLM)
        M -->|Generate Response| N[Precise Final Answer]
    end
```