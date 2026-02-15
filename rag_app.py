import os
import argparse
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
import logging

# Configure logging
logging.basicConfig(level=logging.ERROR, format='%(message)s')

VECTOR_DB_PATH = "data/vector_store"
EMBEDDING_MODEL = "nomic-embed-text"
LLM_MODEL = "mistral" 

def get_retriever():
    if not os.path.exists(VECTOR_DB_PATH):
        raise FileNotFoundError(f"Vector store not found at {VECTOR_DB_PATH}. Run process_and_embed.py first.")
        
    embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL)
    vectorstore = Chroma(persist_directory=VECTOR_DB_PATH, embedding_function=embeddings)
    
    # Configure retriever
    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 3}
    )
    return retriever

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

def query_rag(question):
    retriever = get_retriever()
    llm = ChatOllama(model=LLM_MODEL)
    
    template = """Answer the question based only on the following context:
    {context}
    
    Question: {question}
    
    If you don't know the answer, just say that you don't know, don't try to make up an answer.
    """
    
    prompt = ChatPromptTemplate.from_template(template)
    
    rag_chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    
    print(f"Thinking...")
    for chunk in rag_chain.stream(question):
        print(chunk, end="", flush=True)
    print("\n")

def main():
    parser = argparse.ArgumentParser(description="Query Elasticsearch RAG")
    parser.add_argument("query", nargs="?", help="The question to ask")
    args = parser.parse_args()
    
    if args.query:
        query_rag(args.query)
    else:
        while True:
            try:
                question = input("\nAsk a question (or 'q' to quit): ")
                if question.lower() in ['q', 'quit', 'exit']:
                    break
                if not question.strip():
                    continue
                query_rag(question)
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Error: {e}")

if __name__ == "__main__":
    main()
