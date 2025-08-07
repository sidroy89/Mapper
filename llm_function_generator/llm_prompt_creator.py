import json
import os

def prepare_transformation_prompt(ims_payload_path, target_schema_path, field_mappings_path):

    import json
    
    with open(ims_payload_path, 'r') as f:
        ims_payload = json.load(f)

    with open(target_schema_path, 'r') as f:
        target_schema = json.load(f)

    with open(field_mappings_path, 'r') as f:
        field_mappings = json.load(f)

    prompt = f"""
You are a transformation function generator. Your job is to write Python functions that transform an input JSON (IMS payload) into a new JSON structure (target schema), using a list of field mappings.

The IMS payload contains the actual data.
The target schema defines the structure the output JSON must follow.
The mappings define which IMS field corresponds to which target field.

Your function must:
- The function input should only be the `ims_payload`.
- Be written in Python.
- Return a new JSON object matching the structure of the target schema.
- **Only include final field names and values.**
- **Do NOT include metadata like 'description', 'dataType', etc.**
- The output should be a clean JSON payload matching the RMS format.
- the final output should be a json, it could use a dict and then json.dump()

Use the mappings to copy or transform values from the IMS payload into the correct location in the target format.
Only write the function. Do not return anything else. No text saying this is the fucntion and this is what it does, just the python function.

---

### IMS Payload Sample:
{json.dumps(ims_payload, indent=2)}

---

### Target RMS Schema Format:
{json.dumps(target_schema, indent=2)}

---

### Mappings Between Fields:
{json.dumps(field_mappings, indent=2)}

---

Write a Python function that takes `ims_payload` as input and returns a new JSON matching the RMS schema using the field mappings above.
    """

    return prompt


#def prepare_sql_function_prompt(field_mappings_path):
    import json
    import os

    with open(field_mappings_path, 'r') as f:
        field_mappings = json.load(f)

    prompt = f"""
You are a SQL query generator embedded inside a Python-based data integration assistant.

You are given:

A list of field mappings between an **external schema** and an **internal IMS database**.

Each mapping contains:
- `external_field`: the field path (e.g., "booking_details.booking_reference_number")
- `matched_ims_field`: contains:
    - `column`: actual column name
    - `table`: source table name
    - `database_name`: source DB
    - Optional `relationship`: contains join details such as:
        - `target_table`
        - `source_column`
        - `target_column`
        - `type` (e.g., "many_to_one, one_to_many")

---

Your task:

Write a Python function named `get_queries()` that does the following:

### 1. SQL Query Generation
- Group field mappings by `database_name` and `table`.
- Generate one SQL `SELECT` query per unique `(database_name, table)` group.
- Fully qualify each selected column using `table.column`.
- Use `AS` aliases for each selected column, replacing `.` in `external_field` with `_`
  (e.g., "booking_details.booking_reference_number" → AS booking_details_booking_reference_number).
- If a mapping contains a `relationship`, apply a `LEFT JOIN` within the same database using the provided relationship metadata.
-Important: If any fields in the field mapping are located in different databases (i.e., the `database_name` is not the same), then a single SQL query will NOT work. You must handle these cases using multiple SQL queries.
    - DO NOT attempt cross-database joins in SQL — PostgreSQL does not allow direct joins across databases.
    - Instead, identify which tables reside in which databases based on the `database_name` field in the mappings.
    - Group the fields by database and generate separate SQL queries for each group of tables per database.
    - Use the provided `fetch_data(database_name, query)` function to fetch results for each SQL query independently.
    - After fetching, perform any join logic in Python memory using dictionaries or lookups.
    - Always split the logic into:
        - Multiple SQL queries (one per database)
        - In-memory Python logic to simulate joins across databases
    - Absolutely avoid writing a SQL query that references tables from more than one database.

    Your final function should always follow this pattern for multi-database mappings.

###  3. Result Assembly

- Construct a Python dictionary where:
  -  Each row from the query result should be turned into its own nested dictionary based on the external field path.
  - Each key is the `external_field`, with dot notation converted to nested dictionaries.
    - Example: `"booking_details.booking_reference_number"` becomes:
    {{
      "booking_details": {{
        "booking_reference_number": "<value>"
      }}
    }}
- Do **not** include any metadata (like column name, table, data type, database, description).
- Only include actual field values retrieved from the database.

---

###  4. Output

- The final output of `get_queries()` should be a list of nested Python dictionaries, where each dictionary represents one row of result data and follows the nested structure derived from `external_field`.
- THIS IS IMPORTANT - Return this list as a JSON string using `json.dumps(...)` before returning.
- Do not include comments, markdown, or explanations.
- Only generate the function `get_queries()`.
- The output should not, absolutely not have anything other than the python code

---

FIELD MAPPINGS:

{json.dumps(field_mappings, indent=2)}
"""
    return prompt


def prepare_sql_function_prompt(field_mappings_path):
    import json

    with open(field_mappings_path, 'r') as f:
        field_mappings = json.load(f)

    prompt = f"""
You are a SQL and data transformation assistant.

Given the following list of field mappings between an external schema and one or more internal databases, write a Python function named `get_queries()`.


Each mapping includes:
- `external_field`: external field path (dot-separated)
- `matched_ims_field`: contains:
    - `column`, `table`, `database_name`
    - optional `relationship`: (`source_column`, `target_table`, `target_column`, `type`)

Your function should:

1. Group fields by `database_name`.
2. For each database group:
   - Generate a SQL `SELECT` query.
   - Join tables within the same database using LEFT JOINs if `relationship` is defined.
   - Fully qualify columns (`table.column AS alias`), where alias is `external_field` with `.` replaced by `_`.

3. For each query, use `fetch_data(database_name, query)` to retrieve results.

4. Combine the result sets in Python:
   - Simulate cross-database joins in memory using dictionaries.
   - Flatten nested fields: final output should be a flat dictionary per row.
     For example: "job.order.number" → "job_order_number" as the key in output.

5. Return a list of flat dicts (1 per row), using `json.dumps(...)`.

6.Function Signature:

def get_queries(field_mappings: List[Dict[str, Any]], fetch_data: Callable[[str, str], List[Dict[str, Any]]]) -> List[Dict[str, Any]]:

Constraints:

- field_mappings is a parsed list of dicts (not a file path).
- fetch_data(db_name, query) returns list of rows (dicts).
- No file I/O inside the function.
- Output must be a list of flat dicts (e.g., job.order.number → job_order_number).
- Function must be stateless and self-contained.


Only return the function definition for `get_queries()`. No explanations, no extra output.

FIELD MAPPINGS:

{json.dumps(field_mappings, indent=2)}
"""
    return prompt


#def prepare_sql_function_prompt(field_mappings_path):
    import json

    with open(field_mappings_path, 'r') as f:
        field_mappings = json.load(f)
    
    prompt =f"""

  "role": "system",
  "content": [
    "You are an expert Python code generator.",
    "Output *only* valid Python code with these exact imports and signature:",
    "",
    "
python",
    "import json",
    "from typing import Any, Callable, Dict, List",
    "",
    "def fetch_booking_data(",
    "    mappings_json: str,",
    "    fetch_data: Callable[[str, str], List[Dict[str, Any]]]",
    ") -> str:",
    "    \"\"\"",
    "    :param mappings_json: JSON-encoded list of field mappings.",
    "    :param fetch_data: function(database_name, sql) → List[Dict[str,Any]]",
    "    :returns: JSON string of all requested external_fields, one dict per root record.",
    "    \"\"\"",
    "    # your code here",
    "
",
    "",
    "Inside that function you must:",
    "1. mappings = json.loads(mappings_json)",
    "2. Identify the root mapping (first mapping with no relationship) and set:",
    "   - root_table = mapping['matched_ims_field']['table']",
    "   - root_col   = mapping['matched_ims_field']['column']",
    "   - root_alias = f\"{{root_table}}__{{root_col}}\"",
    "3. Group mappings by matched_ims_field.database_name, then by matched_ims_field.table.",
    "4. For each database:",
    "   a. Assign each table a letter alias (a, b, c, ...).",
    "   b. Build one SELECT that:",
    "      - Selects each column as {{alias}}__{{column}}.",
    "      - Uses FROM <db>.<table> AS <alias> and JOIN <db>.<other_table> AS <alias2> ON alias.source_column = alias2.target_column for same-DB relationships.",
    "   c. Call rows = fetch_data(database_name, sql_query).",
    "   d. For each row, do:",
    "      
python",
    "      record = final_records.setdefault(row[root_alias], {{}})",
    "      record.update({{",
    "          mapping['external_field']: row[f\"{{alias}}__{{mapping['matched_ims_field']['column']}}\"]",
    "          for each mapping in this table",
    "      }})",
    "
",
    "5. After all same-DB processing, handle cross-DB relationships:",
    "   a. For each mapping with relationship.target_table in a different database:",
    "      - Run SELECT on the target DB/table via fetch_data.",
    "      - Build a lookup: {{ row[target_column]: row }}.",
    "      - For each record in final_records, if its foreign-key value matches a lookup key, update record[external_field] with the target row's target_column.",
    "6. Finally:",
    "   
python",
    "   return json.dumps(list(final_records.values()))",
    "
",
    "",
    "Do not output any text outside the code block above."

 user prompt

  "role": "user",
  "content": {json.dumps(field_mappings, indent=2)}

"""
    return prompt