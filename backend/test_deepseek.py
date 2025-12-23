#!/usr/bin/env python3
"""
Quick test script to verify DeepSeek API is working
"""
import os
import sys
from dotenv import load_dotenv

# Load environment variables
env_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(env_path)

# Test API key
api_key = os.getenv("DEEPSEEK_API_KEY")
if not api_key:
    print("❌ ERROR: DEEPSEEK_API_KEY not found in .env file")
    sys.exit(1)

print(f"✅ API Key found: {api_key[:10]}...{api_key[-4:]}")

# Test API connection
import requests

print("\n🔄 Testing DeepSeek API connection...")

headers = {"Authorization": f"Bearer {api_key}"}
payload = {
    "model": "deepseek-chat",
    "messages": [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Say 'Hello, DeepSeek is working!' in one sentence."}
    ],
    "max_tokens": 50,
    "temperature": 0.7,
}

try:
    response = requests.post(
        "https://api.deepseek.com/v1/chat/completions",
        headers=headers,
        json=payload,
        timeout=30
    )
    response.raise_for_status()
    
    result = response.json()
    ai_response = result.get("choices", [{}])[0].get("message", {}).get("content", "")
    
    print(f"✅ DeepSeek API is working!")
    print(f"📝 Response: {ai_response}")
    print(f"\n💰 Usage: {result.get('usage', {})}")
    
except requests.exceptions.RequestException as e:
    print(f"❌ API Error: {e}")
    if hasattr(e, 'response') and e.response is not None:
        print(f"Response: {e.response.text}")
    sys.exit(1)

print("\n✅ All tests passed! Your backend is ready to use DeepSeek.")
