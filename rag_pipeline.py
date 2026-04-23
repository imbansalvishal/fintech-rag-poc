import os
from pathlib import Path
from dotenv import load_dotenv

# Absolute path resolution (Best Practice)
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

# Add this inside build_rag_pipeline if you want to force re-indexing
import shutil
if os.path.exists("./chroma_db"):
    shutil.rmtree("./chroma_db")

# Debugging (Keep these until the first successful run)
print(f"--- Debug: Looking for .env at {env_path}")
print(f"--- Debug: Key found: {'Yes' if os.getenv('GOOGLE_API_KEY') else 'No'}")

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import PromptTemplate
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_classic.chains import create_retrieval_chain

# Load environment variables
load_dotenv()


def build_rag_pipeline():
    print("1. Initializing Financial Data Loader...")
    # Point this to your sample PDF
    loader = PyPDFLoader("./data/sample_file.pdf")
    documents = loader.load()

    print("2. Chunking Documents...")
    # Splitting text into 1000-character chunks with 200 characters of overlap for context, you can adjust these values as needed.
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = text_splitter.split_documents(documents)
    print(f"   -> Created {len(chunks)} chunks.")

    print("3. Generating Embeddings and Storing in ChromaDB...")

    api_key = os.getenv("GOOGLE_API_KEY")
    embeddings = GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-001",
        google_api_key=api_key
    )

    # We will use a more manual approach to ensure the vectors are mapped correctly
    print(f"   -> Processing {len(chunks)} chunks...")

    texts = [doc.page_content for doc in chunks]
    metadatas = [doc.metadata for doc in chunks]

    # Use 'from_texts' which is often more stable than 'from_documents' in this specific library version
    vector_store = Chroma(
        embedding_function=embeddings,
        persist_directory="./chroma_db"
    )

    for i in range(len(texts)):
        try:
            vector_store.add_texts(texts=[texts[i]], metadatas=[metadatas[i]])
            if i % 10 == 0:
                print(f"      - Indexed {i}/{len(texts)} chunks...")
        except Exception as e:
            print(f"      ! Skipping chunk {i} due to error: {e}")
            continue

    retriever = vector_store.as_retriever(search_kwargs={"k": 3})

    print("4. Initializing the LLM and Chain...")

    # Explicitly pass the google_api_key here as well
    llm = ChatGoogleGenerativeAI(
        model="gemini-flash-latest",
        temperature=0.2,
        google_api_key=api_key
    )

    # Define the strict enterprise prompt
    template = """
    You are a highly precise Financial Data Assistant. 
    Use ONLY the following retrieved context to answer the user's question. 
    If the answer is not contained in the context, say "I do not have enough information to answer this based on the provided documents."
    Do not hallucinate.

    Context: {context}

    Question: {input}

    Answer:
    """
    prompt = PromptTemplate.from_template(template)

    combine_docs_chain = create_stuff_documents_chain(llm, prompt)
    retrieval_chain = create_retrieval_chain(retriever, combine_docs_chain)

    return retrieval_chain


if __name__ == "__main__":
    # Ensure you have a PDF in the data folder before running
    if not os.path.exists("./data/sample_file.pdf"):
        print("Please place a PDF named 'sample_file.pdf' in the ./data/ directory.")
        exit()

    rag_system = build_rag_pipeline()

    print("\n--- RAG Pipeline Ready ---")
    while True:
        user_query = input("\nAsk a question about the document (or type 'exit'): ")
        if user_query.lower() == 'exit':
            break

        print("\nRetrieving and Generating Answer...")
        response = rag_system.invoke({"input": user_query})

        print("\n[Generated Answer]:")
        print(response["answer"])