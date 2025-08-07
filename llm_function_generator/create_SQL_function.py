import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from llm_function_generator.llm_prompt_creator import prepare_sql_function_prompt

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def save_function_to_file(function_code, path="generated_functions/sql_query_generator.py"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        f.write(function_code)
    print(f"\n SQL function saved to {path}")


def get_sql_function_from_llm(prompt):
    print("Sending SQL function prompt to OpenAI...")

    response = client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": "You are an expert SQL developer who writes Python functions that generate SQL queries from mapping metadata."},
            {"role": "user", "content": prompt}
        ],
        temperature=0
    )

    return response.choices[0].message.content


def create_sql_function_from_mappings(
    mapping_path,
    output_dir="generated_functions",
    function_name="generate_sql_queries"
):
    # Step 1: Load mapping JSON if it's a file path
    if isinstance(mapping_path, str):
        with open(mapping_path, "r") as f:
            mappings_data = json.load(f)
    else:
        mappings_data = mapping_path  # Allow programmatic call with pre-loaded data

    # Step 2: Generate the prompt
    prompt = prepare_sql_function_prompt(mapping_path)

    print("\nPrompt sent to LLM:\n")
    print(prompt)

    # Step 3: Get function code from OpenAI
    function_code = get_sql_function_from_llm(prompt)

    # Step 4: Save function to file
    output_path = os.path.join(output_dir, function_name + ".py")
    save_function_to_file(function_code, output_path)

    return output_path
