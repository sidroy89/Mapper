```python
from typing import List, Dict, Any, Callable
import json
from collections import defaultdict

def get_queries(field_mappings: List[Dict[str, Any]], fetch_data: Callable[[str, str], List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
    # Group fields by database_name
    db_groups = defaultdict(list)
    for mapping in field_mappings:
        db_name = mapping['matched_ims_field']['database_name']
        db_groups[db_name].append(mapping)

    # Generate SQL SELECT queries and fetch data
    data = {}
    for db_name, mappings in db_groups.items():
        select_fields = []
        join_clauses = []
        for mapping in mappings:
            ims_field = mapping['matched_ims_field']
            column = ims_field['column']
            table = ims_field['table']
            alias = mapping['external_field'].replace('.', '_')
            select_fields.append(f"{table}.{column} AS {alias}")
            if ims_field.get('relationship'):
                rel = ims_field['relationship']
                source_column = rel['source_column']
                target_table = rel['target_table']
                target_column = rel['target_column']
                join_clauses.append(f"LEFT JOIN {target_table} ON {table}.{source_column} = {target_table}.{target_column}")
        query = f"SELECT {', '.join(select_fields)} FROM {table} {' '.join(join_clauses)}"
        data[db_name] = fetch_data(db_name, query)

    # Combine the result sets in Python
    combined_data = []
    for db_name, rows in data.items():
        for row in rows:
            flat_row = {k.replace('.', '_'): v for k, v in row.items()}
            combined_data.append(flat_row)

    # Return a list of flat dicts
    return [json.dumps(row) for row in combined_data]
```
This function groups the field mappings by database, generates SQL SELECT queries for each database, fetches the data, combines the result sets in Python, and returns a list of flat dictionaries.