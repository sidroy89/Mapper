import os
import openai
from dotenv import load_dotenv
from llm_function_generator.llm_prompt_creator import prepare_transformation_prompt

load_dotenv()
from openai import OpenAI



client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
def save_function_to_file(function_code, path="generated_functions/transform_ims_to_external.py"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        f.write(function_code)
    print(f"\n Function saved to {path}")

def get_transformation_function_from_llm(prompt):
    print(" Sending prompt to OpenAI...")

    response = client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": "You are a Python expert who transforms JSON payloads."},
            {"role": "user", "content": prompt}
        ],
        temperature=0
    )

    return response.choices[0].message.content


def create_transformation_function(
    ims_payload_path,
    external_schema_path,
    mapping_path,
    output_dir="generated_functions",
    function_name="transform_ims_to_external"
):
    # Step 1: Generate prompt
    prompt = prepare_transformation_prompt(
        ims_payload_path=ims_payload_path,
        target_schema_path=external_schema_path,
        field_mappings_path=mapping_path
    )

    print("\n Prompt sent to LLM:\n")
    print(prompt)

    # Step 2: Call OpenAI (optional — disabled for now)
    function_code = get_transformation_function_from_llm(prompt)

    # Step 3: Save function (disabled for now)
    output_path = os.path.join(output_dir, function_name + ".py")
    save_function_to_file(function_code, output_path)
    return output_path

    return None  # Placeholder until LLM call is enabled
