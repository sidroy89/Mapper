import sys
import os
from transformers import pipeline

class IntentClassifier:
    def __init__(self):
        self.classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
        self.candidate_labels = ["MAP_FIELD", "MAP_JSON", "LIST_COLLECTIONS", "HELP" , "FIND_IMS_FIELD_BASED_ON_DESCRCIPTION", "CREATE_TRANSFORMATION_FUNNCTION", "CREATE_IMS_VECTOR", "GENERATE_SQL_QUERIES"]

    def classify(self, message):
        if message == "exit agent":
            print(" Exiting agent.")
            sys.exit(0)
        result = self.classifier(message, self.candidate_labels)
        intent = result['labels'][0]  # Top prediction
        score = result['scores'][0]
        print(f"Classification confidence: {score:.4f}")
        return intent if score > 0.3 else "UNKNOWN"
