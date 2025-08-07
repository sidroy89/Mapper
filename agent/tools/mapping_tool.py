from chromadb import PersistentClient
from sentence_transformers import SentenceTransformer
import re
import sqlite3
import json


IMS_COLLECTION_NAME = "ims_vectors"
model = SentenceTransformer("all-MiniLM-L6-v2")


class MappingTool:
    def __init__(self, k=1):
        PERSIST_DIR = "./vector_storage"
        self.client = PersistentClient(path=PERSIST_DIR)
        self.collection = self.client.get_collection(IMS_COLLECTION_NAME)
        self.k = k
        self.conn = sqlite3.connect("mock_schema.db")
        import os
        print(" Connected to DB at:", os.path.abspath("mock_schema.db"))
        self.cursor = self.conn.cursor()


    def list_collections(self):
        return self.client.list_collections()
    
    def _get_relationship_from_db(self, column_name, table_name, db_name):
        query = """
            SELECT relationship FROM column_metadata
            WHERE column_name = ? AND table_name = ? AND db = ?
        """
        self.cursor.execute(query, (column_name, table_name, db_name))
        result = self.cursor.fetchone()
        #print(f"[DEBUG] DB lookup result: {result} for column={column_name}, table={table_name}, db={db_name}")

        return result[0] if result else None

    def _parse_metadata(self, document: str):
        """
        Parse metadata like column name, description, data type, table name, and database name
        from the Chroma document string.
        """
        match = re.match(
            r"(?P<column_name>[^—]+)\s+—\s+(?P<description>.+?)\s+\(type:\s+(?P<data_type>[^,]+),\s+table:\s+(?P<table_name>[^,]+),\s+database:\s+(?P<database_name>[^)]+)\)",
            document
        )

        if match:
            return match.groupdict()

        # Fallback if parsing fails
        return {
            "column_name": document,
            "description": None,
            "data_type": None,
            "table_name": None,
            "database_name": None
        }
    
    def _fetch_metadata_from_db(self, column_name: str):
        query = """
        SELECT column_name, description, data_type, table_name, db
        FROM column_metadata
        WHERE column_name = ?
        """
        result = self.cursor.execute(query, (column_name,)).fetchone()

        if result:
            return {
                "column_name": result[0],
                "description": result[1],
                "data_type": result[2],
                "table_name": result[3],
                "db": result[4]
            }

        return {
            "column_name": column_name,
            "description": None,
            "data_type": None,
            "table_name": None,
            "db": None
    }


        





    # def map_description(self, description, k=1):
    #     embedding = model.encode(description)
    #     result = self.collection.query(
    #         query_embeddings=[embedding.tolist()],
    #         n_results=k,
    #         include=["documents", "distances"]
    #     )

    #     if not result["documents"][0]:
    #         return {
    #             "matched_ims_field": "No match found",
    #             "similarity_score": 0,
    #             "table_name": None,
    #             "database_name": None,
    #             "relationship": None
    #         }

    #     document = result['documents'][0][0]
    #     similarity = result['distances'][0][0]

    #     metadata = self._parse_metadata(document)

    #     # 🆕 Fetch relationship from the SQLite DB
    #     relationship_str = self._get_relationship_from_db(
    #         metadata["column_name"], metadata["table_name"], metadata["database_name"]
    #     )
    #     relationship = json.loads(relationship_str) if relationship_str else None


    #     return {
    #         "matched_ims_field": metadata["column_name"],
    #         "table_name": metadata["table_name"],
    #         "database_name": metadata["database_name"],
    #         "similarity_score": similarity,
    #         "relationship": relationship
    #     }

    def map_description(self, description, k=1):
        embedding = model.encode(description)
        result = self.collection.query(
            query_embeddings=[embedding.tolist()],
            n_results=k,
            include=["documents", "distances"]
        )

        if not result["documents"][0]:
            return {
                "matched_ims_field": "No match found",
                "similarity_score": 0,
                "table_name": None,
                "database_name": None,
                "relationship": None
            }

        document = result['documents'][0][0]
        similarity = result['distances'][0][0]

        column_name = document.split("—")[0].strip()

        metadata = self._fetch_metadata_from_db(column_name)

        relationship_str = self._get_relationship_from_db(
            metadata["column_name"], metadata["table_name"], metadata["db"]
        )
        relationship = json.loads(relationship_str) if relationship_str else None

        return {
            "matched_ims_field": metadata["column_name"],
            "table_name": metadata["table_name"],
            "database_name": metadata["db"],
            "similarity_score": similarity,
            "relationship": relationship
        }



    def map_field(self, field_name, field_description):
        combined_input = f"{field_name}-{field_description}"
        embedding = model.encode(combined_input)

        result = self.collection.query(
            query_embeddings=[embedding.tolist()],
            n_results=self.k,
            include=["documents", "distances"]
        )

        if not result["documents"][0]:
            return {
                "external_field": combined_input,
                "matched_ims_field": {
                    "column": "No match found",
                    "table": None,
                    "description": None,
                    "data_type": None
                },
                "similarity_score": 0
            }

        document = result["documents"][0][0]
        similarity = result["distances"][0][0]

        column_name = document.split("—")[0].strip()

        metadata = self._fetch_metadata_from_db(column_name)

        relationship_str = self._get_relationship_from_db(
            metadata["column_name"], metadata["table_name"], metadata["db"]
        )
        relationship = json.loads(relationship_str) if relationship_str else None

        return {
            "external_field": combined_input,
            "matched_ims_field": {
                "column": metadata.get("column_name"),
                "table": metadata.get("table_name"),
                "description": metadata.get("description"),
                "data_type": metadata.get("data_type"),
                "database_name": metadata.get("db"),
                "relationship": relationship
            },
            "similarity_score": similarity
        }

