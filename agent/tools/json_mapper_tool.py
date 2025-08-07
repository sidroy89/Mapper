import sys
import os
import sqlite3
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


import json
from agent.tools.mapping_tool import MappingTool

class JSONMapper:
    def __init__(self):
        self.mapping_tool = MappingTool()

    def flatten_fields_recursive(self, schema, parent_key=""):
        fields = []

        if isinstance(schema, list) and schema:
            schema = schema[0]

        for key, value in schema.items():
            full_key = f"{parent_key}.{key}" if parent_key else key

            if isinstance(value, dict):
                if "description" in value:
                    fields.append(f"{full_key} — {value['description']}")
                else:
                    fields.extend(self.flatten_fields_recursive(value, parent_key=full_key))

            elif isinstance(value, list) and value and isinstance(value[0], dict):
                fields.extend(self.flatten_fields_recursive(value[0], parent_key=full_key))

        return fields
    
    # def map_fields_from_db(self, db_path, output_path=None):
    #     conn = sqlite3.connect(db_path)
    #     cursor = conn.cursor()
    #     cursor.execute("SELECT column_name, description, data_type, table_name, db FROM column_metadata")
    #     rows = cursor.fetchall()
    #     conn.close()

    #     mappings = []

    #     for row in rows:
    #         field_name = row[0]
    #         description = row[1]
    #         table_name = row[3]
    #         database_name = row[4]

    #         result = self.mapping_tool.map_field(field_name, description)

    #         mappings.append({
    #             "external_field": field_name,
    #             "ims_field": result["matched_ims_field"],
    #             "table_name": table_name,
    #             "database_name": database_name,
    #             "similarity_score": result["similarity_score"]
    #         })

    #     if output_path:
    #         os.makedirs(os.path.dirname(output_path), exist_ok=True)
    #         with open(output_path, "w") as out_file:
    #             json.dump(mappings, out_file, indent=2, ensure_ascii=False)
    #         print(f"Mapping results saved to: {output_path}")

    #     return mappings

    
    def map_json_fields(self, schema_path, output_path=None):
         # Load the external JSON schema
        with open(schema_path, 'r') as f:
            schema = json.load(f)

        # Flatten external fields for mapping
        fields = self.flatten_fields_recursive(schema)

        mappings = []
        for item in fields:
            # Safely split field and description if possible
            if " — " in item:
                field_name, description = item.split(" — ", 1)
            else:
                field_name = item
                description = ""

            # Run the mapping
            mapping_result = self.mapping_tool.map_field(field_name, description)

            # Clean field name from combined format back to pure field
            mappings.append({
                "external_field": field_name.strip(),
                "matched_ims_field": mapping_result["matched_ims_field"],
                "similarity_score": mapping_result["similarity_score"]
            })


        # Optional: write to JSON file
        if output_path:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, "w") as out_file:
                json.dump(mappings, out_file, indent=2, ensure_ascii=False)
            print(f"Mapping results saved to: {output_path}")

        if not output_path:
            filename = os.path.basename(schema_path)  # e.g. test_booking_db.json
            name_without_ext = os.path.splitext(filename)[0]  # e.g. test_booking_db
            project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
            output_dir = os.path.join(project_root, "output_mappings")
            os.makedirs(output_dir, exist_ok=True)
            output_path = os.path.join(output_dir, f"{name_without_ext}_mapping.json")

        # Write to file
        print(f"Saved output to: {output_path}")
        with open(output_path, "w") as out_file:
            json.dump(mappings, out_file, indent=2, ensure_ascii=False)
        print(f"Mapping results saved to: {output_path}")
    
        return mappings

