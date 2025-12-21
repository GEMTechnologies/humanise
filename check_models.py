import os
import requests
from dotenv import load_dotenv

load_dotenv("backend/.env")
api_key = os.getenv("HF_API_KEY")
headers = {"Authorization": f"Bearer {api_key}"}

models = [
    "google/flan-t5-large",
    "google/flan-t5-base",
    "humarin/chatgpt_paraphraser_on_T5_base",
    "Vamsi/T5_Paraphrase_Paws",
    "google/gemma-1.1-7b-it",
    "Qwen/Qwen2.5-7B-Instruct",
    "bigscience/bloomz-560m",
    "facebook/opt-1.3b",
    "gpt2",
    "tuner007/pegasus_paraphrase"
]

print("Checking Model Availability...")
for model in models:
    url = f"https://api-inference.huggingface.co/models/{model}"
    try:
        # Send a dummy payload
        resp = requests.post(url, headers=headers, json={"inputs": "test"})
        print(f"[{resp.status_code}] {model}")
        if resp.status_code == 200 or resp.status_code == 503:
            print(f"✅ FOUND WORKING MODEL: {model}")
            break
    except Exception as e:
        print(f"[ERR] {model}: {e}")
