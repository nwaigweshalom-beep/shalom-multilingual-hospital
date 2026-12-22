import os
from filereader import load_hospital_pdf
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from dotenv import load_dotenv

load_dotenv()

embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

INDEX_PATH = "hospital_index"

if os.path.exists(INDEX_PATH):
    # FAST - load from disk, no PDF, no embedding again
    db = FAISS.load_local(INDEX_PATH, embeddings, allow_dangerous_deserialization=True)
    print("Loaded hospital_index from disk - FAST!")
    chunks = []  # we no need chunks again
else:
    # SLOW - only first time
    print("First time - creating index, wait once...")
    docs = load_hospital_pdf()
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(docs)
    db = FAISS.from_documents(chunks, embeddings)
    db.save_local(INDEX_PATH)
    print("Saved hospital_index!")

retriever = db.as_retriever(search_kwargs={"k": 2})
print("index ready!")