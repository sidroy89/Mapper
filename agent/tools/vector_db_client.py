import chromadb
from chromadb import PersistentClient
from chromadb.config import Settings

PERSIST_DIR= "./vector_storage"
client= PersistentClient(path=PERSIST_DIR)