from llm_prompt_creator import *
from pathlib import Path
import json

ROOT_DIR= Path(__file__).resolve().parents[1]

IMS_PAYLOAD_PATH= "agent/payloads/MockIMSPayload.json"
TARGET_SCHEMA_PATH= ROOT_DIR / "schemas" / "external" / "RMS" / "RMSForwardingTask.json"
MAPPINGS_PATH = ROOT_DIR / "output_mappings" / "RMSForwardingTask_mapping.json"

prompt = prepare_transformation_prompt(
    IMS_PAYLOAD_PATH,
    TARGET_SCHEMA_PATH,
    MAPPINGS_PATH
)

prompt = prepare_sql_function_prompt(MAPPINGS_PATH)

print(prompt[:])  # Just print first 1000 characters to verify
