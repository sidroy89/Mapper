Python 3.11.3

TrAInsformer
TrAInsformer is a developer-facing tool for automatic mapping and transformation function generation between internal and external data schemas. It leverages vector embeddings and LLMs to match fields, generate SQL queries, and produce Python transformation logic. TrAInsformer is designed to accelerate backend integration and data interoperability in logistics and enterprise systems.

Features
Semantic field search: Use natural language queries (e.g., "tare weight of container") to identify the most relevant fields, including full metadata like table, column, and database information

Field mapping engine: Automatically map external JSON schema fields to internal IMS fields using vector similarity and contextual matching

LLM-based transformation generation: Generate Python transformation functions to convert IMS payloads into external JSON schema formats

SQL generation: Automatically generate SQL queries based on field mappings to extract relevant data from relational databases

Agent-driven workflow: Supports user intent-based automation for embedding regeneration, function generation, and mapping tasks

Multi-database and nested schema support: Works across heterogeneous schemas with both nested and flat JSON structures

End-to-end integration: Complete flow from field mapping to SQL extraction to final JSON transformation


Installation
Clone the repository:

git clone https://github.com/your-username/TrAInsformer.git


python3 -m ims_mapping_venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate

Install dependencies:
pip install -r requirements.txt


Usage
To run TrAInsformer, use the command line interface:

python -m agent.slm_agent.controller

Make sure your virtual environment is activated and all required schema files (e.g., IMS payloads, external JSON schemas, and database files like booking_db.sqlite) are correctly placed in the appropriate folders as referenced by your workflow.

Follow the on-screen prompts to classify intents, map fields, generate transformation or SQL functions, or perform schema field search.

explanation of files: 
TrAInsformer/
├── agent/
│   ├── payloads/                    # Example IMS payloads (mock data)
│   ├── slm_agent/                   # Core agent logic (entry point: controller.py)
|   │   ├── controller.py            # Main entry point
|   |   ├──intent_classifier.py      # SLM model to classify intent of user for agentic flow
│   └── tools/                       # Embedding, mapping, and vector search utilities
|   |   ├──embeddingutils.py         # used to cretae vector embeddings for the IMS database
|   |   ├──json_mapper_tool.py       # Used to crate mappings from external payload schema JSON
|   |   ├──mapping_tool.py           # Used to make mappings between external fields or descriptions and IMS fields
|   |   ├──vector_db_client.py       # Used to initilasie ChromaDB persistent Client
│
├── generated_functions/            # Auto-generated SQL and transformation functions are stored here
│
├── llm_function_generator/         # Scripts to create prompts and generate functions using LLMs
|   ├──llm_prompt_maker.py          # Used to generate Prompts for SQL generation and Transofrmation Function generation
|   ├──create_transformation_function.py # Used to send transformation prompt to OpenAI API
|   ├──create_SQL_funtion.py         # Used to send SQL generatoin prompt to OpenAI API
│
├── output_mappings/                # Output JSON mappings between external and IMS schemas
│
├── payloads/                       # Duplicate or test IMS payloads
│
├── prompts/                        # Prompt templates for classification and SQL generation
│
├── schemas/                        # JSON schema definitions for IMS and external systems
│
├── scripts/                        # One-off or test scripts for mapping and search
│
├── booking_db.sqlite               # Sample booking database
├── ims_db.sqlite                   # Sample IMS database
│
├── requirements.txt                # Python dependencies
├── README.md                       # Project documentation
├── test_gen_function.py            # Script to test generated functions
├── showdb.py                       # Utility to inspect SQLite DB structure
├── controller.py                   # Main CLI entry point
