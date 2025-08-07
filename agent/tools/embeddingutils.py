import json
import os
from sentence_transformers import SentenceTransformer
from chromadb import PersistentClient
from chromadb.config import Settings
import sqlite3

# === Constants and Paths ===
CURRENT_FILE = os.path.abspath(__file__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(CURRENT_FILE)))
IMS_SCHEMA_PATH = os.path.join(BASE_DIR, "schemas/master/MockSchemaIMS.json")
EXTERNAL_SCHEMA_PATH = os.path.join(BASE_DIR, "schemas/external/RMS/RMSForwardingTask.json")
PERSIST_DIR = os.path.join(BASE_DIR, "vector_storage")
IMS_COLLECTION_NAME = "ims_vectors"
EXTERNAL_COLLECTION_NAME = "external_vectors"


# === Load model and Chroma client ===
model = SentenceTransformer('all-MiniLM-L6-v2')
client = PersistentClient(path=PERSIST_DIR)

# === Load JSON Schema ===
def load_schema(path):
    with open(path, 'r') as f:
        return json.load(f)
    
def load_fields_from_db(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT column_name, description, data_type, table_name, db FROM column_metadata")
    rows = cursor.fetchall()
    conn.close()

    fields = [
        f"{row[0]} — {row[1]} (type: {row[2]}, table: {row[3]}, database: {row[4]})"
        for row in rows
    ]
    
    return fields, rows  # return both for later use


# === Flatten fields for embedding ===
def flatten_fields(schema, parent_key=""):
    fields = []
    for key, value in schema.items():
        full_key = f"{parent_key}.{key}" if parent_key else key

        if isinstance(value, dict) and "description" in value:
            description = value.get("description", "No description provided.")
            fields.append(f"{full_key} — {description}")

        elif isinstance(value, dict):
            fields.extend(flatten_fields(value, parent_key=full_key))

        elif isinstance(value, list) and len(value) > 0 and isinstance(value[0], dict):
            fields.extend(flatten_fields(value[0], parent_key=full_key))

    return fields

# === Generate and store embeddings ===
def generate_and_store_embeddings(schema_path, collection_name):
    schema = load_schema(schema_path)
    fields = flatten_fields(schema)
    embeddings = model.encode(fields)

    # Clear and recreate collection
    try:
        client.delete_collection(collection_name)
    except Exception:
        pass

    collection = client.get_or_create_collection(collection_name)
    ids = [f"{collection_name}_{i}" for i in range(len(fields))]
    collection.add(
        documents=fields,
        ids=ids,
        embeddings=embeddings.tolist()
    )
    print(f"Stored {len(fields)} embeddings in collection: {collection_name}")

def generate_and_store_embeddings_from_db(db_path, collection_name):
    fields, rows = load_fields_from_db(db_path)
    embeddings = model.encode(fields)

    # Create metadatas for each row
    metadatas = [
        {
            "column_name": row[0],
            "description": row[1],
            "data_type": row[2],
            "table_name": row[3],
            "database_name": row[4]
        }
        for row in rows
    ]

    # Clear and recreate collection
    try:
        client.delete_collection(collection_name)
    except Exception:
        pass

    collection = client.get_or_create_collection(collection_name)
    ids = [f"{collection_name}_{i}" for i in range(len(fields))]
    
    collection.add(
        documents=fields,
        ids=ids,
        embeddings=embeddings.tolist(),
        metadatas=metadatas  # ✅ add metadata here
    )

    print(f"Added {len(fields)} documents to collection '{collection_name}'")
    print("Collection list after add:", client.list_collections())
    print(f"Stored {len(fields)} DB-based embeddings in collection: {collection_name}")



# === Run from CLI ===
if __name__ == "__main__":
    DB_PATH = os.path.join(BASE_DIR, "mock_schema.db")
    print("DB_PATH:", DB_PATH)
    generate_and_store_embeddings_from_db(DB_PATH, IMS_COLLECTION_NAME)

    print(client.list_collections())
    print("Embedding generation complete.")
