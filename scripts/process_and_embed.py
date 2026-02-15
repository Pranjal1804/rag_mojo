import os
import glob
from langchain_community.document_loaders import BSHTMLLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_ollama import OllamaEmbeddings
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

DOCS_DIR = "data/docs"
VECTOR_DB_PATH = "data/vector_store"
EMBEDDING_MODEL = "nomic-embed-text"

def load_documents():
    documents = []
    html_files = glob.glob(os.path.join(DOCS_DIR, "*.html"))
    
    logging.info(f"Found {len(html_files)} HTML files to process")
    
    for file_path in html_files:
        try:
            loader = BSHTMLLoader(file_path, open_encoding="utf-8")
            docs = loader.load()
            
            # Add metadata source
            for doc in docs:
                doc.metadata["source"] = file_path
                
            documents.extend(docs)
        except Exception as e:
            logging.error(f"Error loading {file_path}: {e}")
            
    return documents

def split_documents(documents):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len,
        add_start_index=True,
    )
    chunks = text_splitter.split_documents(documents)
    logging.info(f"Split {len(documents)} documents into {len(chunks)} chunks")
    return chunks

def create_vector_store(chunks):
    if not chunks:
        logging.warning("No chunks to process")
        return

    logging.info("Initializing embedding model...")
    embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL)
    
    logging.info("Creating vector store with batch processing...")
    
    # Process in batches to avoid timeouts/memory issues
    BATCH_SIZE = 2
    total_chunks = len(chunks)
    
    # Initialize vectorstore with first batch
    first_batch = chunks[:BATCH_SIZE]
    vectorstore = Chroma.from_documents(
        documents=first_batch,
        embedding=embeddings,
        persist_directory=VECTOR_DB_PATH
    )
    with open("progress.log", "a") as f:
        f.write(f"Processed batch 1/{total_chunks//BATCH_SIZE + 1}\n")
    
    # Add remaining batches
    for i in range(BATCH_SIZE, total_chunks, BATCH_SIZE):
        batch = chunks[i:i + BATCH_SIZE]
        vectorstore.add_documents(batch)
        with open("progress.log", "a") as f:
            f.write(f"Processed batch {i//BATCH_SIZE + 1}/{total_chunks//BATCH_SIZE + 1} ({i+len(batch)}/{total_chunks})\n")
        
    with open("progress.log", "a") as f:
        f.write(f"Vector store created at {VECTOR_DB_PATH}\n")

def main():
    if not os.path.exists(DOCS_DIR):
        logging.error(f"Documents directory {DOCS_DIR} not found")
        return

    docs = load_documents()
    if docs:
        chunks = split_documents(docs)
        create_vector_store(chunks)
    else:
        logging.warning("No documents found/loaded.")

if __name__ == "__main__":
    main()
