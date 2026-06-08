import os
from langchain_chroma import Chroma
from langchain_community.embeddings import HuggingFaceBgeEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from dotenv import load_dotenv

load_dotenv()

CHROMA_DIR = "vector_db"
COLLECTION_NAME = "meeting_transcript"
EMBEEDING_MODEL = "all-MiniLM-L6-v2"

def get_embedding():
    return HuggingFaceBgeEmbeddings(
        model_name = EMBEEDING_MODEL,
        model_kwargs = {'device' : 'cpu' }
    )

def build_vector_store(transcript : str) -> Chroma:
    print("Building Vector Store")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size = 500,
        chunk_overlap = 50
    )
    chunks = splitter.split_text(transcript)

    docs = [
        Document(page_content= chunk, metadata = {'chunk_index' : i})
        for i , chunk in enumerate(chunks)
    ]

    embeddings = get_embedding()
    vector_store = Chroma.from_documents(
        documents=docs,
        embedding=embeddings,
        collection_name=COLLECTION_NAME,
        persist_directory=CHROMA_DIR
    )

    return vector_store

def load_vector_store() ->Chroma:
    embeddings = get_embedding()
    vector_store = Chroma(
        embedding_function=embeddings,
        collection_name=COLLECTION_NAME,
        persist_directory=CHROMA_DIR
    )

    return vector_store

def get_retriever(vectore_store : Chroma, k : int = 4):
    return vectore_store.as_retriever(
        search_type = 'similarity',
        search_kwargs = {"k":k}
    )