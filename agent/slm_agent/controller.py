import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import json


from llm_function_generator.create_transformation_function import create_transformation_function
from slm_agent.intent_classifier import IntentClassifier
from tools.mapping_tool import MappingTool
from tools.json_mapper_tool import JSONMapper
from tools.embeddingutils import generate_and_store_embeddings, generate_and_store_embeddings_from_db, IMS_SCHEMA_PATH, IMS_COLLECTION_NAME,BASE_DIR

# Initialize everything
intent_classifier = IntentClassifier()
mapping_tool = MappingTool()
json_mapper = JSONMapper()

def handle_user_input(user_input):
    intent = intent_classifier.classify(user_input)
    print(f"\n Detected intent: {intent}")

    if intent == "LIST_COLLECTIONS":
        print(mapping_tool.list_collections())

    elif intent == "MAP_FIELD":
        field = input("Enter field name: ")
        description = input("Enter field description: ")
        result = mapping_tool.map_field(field, description)
        print ( f"\nMapped: {result['matched_ims_field']['column']} Database: {result['matched_ims_field']['database_name']} Table: {result['matched_ims_field']['table']}" )

    elif intent == "MAP_JSON":
        json_path = input("Enter JSON schema path: ")
        json_mapper.map_json_fields(json_path)

    elif intent == "HELP":
        print("""
Available commands:

- MAP_FIELD
    Map a single field name + description to the most similar IMS field.

- MAP_JSON
    Map all fields in an external JSON schema to IMS fields.
    Input: Path to JSON schema (e.g. schemas/external/xyz.json)
    Output: Mapping saved to output_mappings/

- LIST_COLLECTIONS
    Lists all available IMS collections/schemas.

- FIND_IMS_FIELD_BASED_ON_DESCRCIPTION
    Search for the closest matching IMS field using a plain-text description.

- CREATE_IMS_VECTOR
    Regenerates vector embeddings from the IMS schema for improved semantic mapping.

- CREATE_TRANSFORMATION_FUNNCTION
    Automatically generates a Python transformation function that converts an IMS payload into the format of an external JSON schema.

- GENERATE_SQL_QUERIES
    Automatically creates SQL query generation logic based on field mappings between IMS and an external schema.

- HELP
    Display this help message.

- exit agent
    Quit the agent.
""")


    elif intent == "EXIT":
        print(" Exiting agent.")
        sys.exit(0)

    elif intent == "FIND_IMS_FIELD_BASED_ON_DESCRCIPTION":
        description = input("Enter description: ")
        result = mapping_tool.map_description(description)
        print(f"\n Mapped: {result['matched_ims_field']} Database: {result['database_name']} Table: {result['table_name']}")

    elif intent == "CREATE_IMS_VECTOR":
        print("Regenerating embeddings from latest schemas...")

        try:
            DB_PATH=os.path.join(BASE_DIR, "mock_schema.db")
            print("Generating Ebeddings from DB_PATH:", DB_PATH)
            generate_and_store_embeddings_from_db(DB_PATH, IMS_COLLECTION_NAME)
            print(" Embeddings regenerated successfully.")
        except Exception as e:
            print(f" Failed to regenerate embeddings: {e}")


    elif intent == "CREATE_TRANSFORMATION_FUNNCTION":
        # Determine true project root (e.g., .../mapper/)
        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))

        # Get user input as relative path from project root
        external_schema_rel = input("Enter path to external schema (e.g. schemas/external/RMS/RMSForwardingTask.json): ")

        # Join safely
        external_schema_path = os.path.join(project_root, external_schema_rel)

        # Load + Map
        print("Generating field mappings between IMS and external schema...")
        mappings = json_mapper.map_json_fields(external_schema_path)

        # Save mappings to disk
        mapping_output_path = os.path.join(project_root, "output_mappings", "RMSForwardingTask_mapping.json")
        os.makedirs(os.path.dirname(mapping_output_path), exist_ok=True)
        with open(mapping_output_path, 'w') as f:
            json.dump(mappings, f, indent=2)

        # Paths
        ims_payload_path = os.path.join(project_root, "payloads", "MockIMSPayload.json")

        # Final Step: Call transformation generation
        print("Sending prompt to LLM to generate transformation function...")
        from llm_function_generator.create_transformation_function import create_transformation_function
        create_transformation_function(
            ims_payload_path=ims_payload_path,
            external_schema_path=external_schema_path,
            mapping_path=mapping_output_path
        )

    elif intent == "GENERATE_SQL_QUERIES":
        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
        # Get user input as relative path from project root
        external_schema_rel = input("Enter path to external schema (e.g. schemas/external/RMS/RMSForwardingTask.json): ")

        # Join safely
        external_schema_path = os.path.join(project_root, external_schema_rel)

        # Load + Map
        #json_mapper = JSONMapper()
        print("Generating field mappings between IMS and external schema...")
        mappings = json_mapper.map_json_fields(external_schema_path)

        # Save mappings to disk
        mapping_output_path = os.path.join(project_root, "output_mappings", "RMSForwardingTask_mapping.json")
        os.makedirs(os.path.dirname(mapping_output_path), exist_ok=True)
        with open(mapping_output_path, 'w') as f:
            json.dump(mappings, f, indent=2)
        
        print("Sending prompt to LLM to generate SQL query function...")
        from llm_function_generator.create_SQL_function import create_sql_function_from_mappings
        create_sql_function_from_mappings(mapping_path=mapping_output_path)



    else:
        print(" Sorry, I didn't understand that.")

if __name__ == "__main__":
    print("  AGENT STARTED. Type your command or 'help' or 'exit agent")
    while True:
        user_input = input("\n Enter your message: ")
        handle_user_input(user_input)
 