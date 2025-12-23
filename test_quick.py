import requests
import json
import time

# First check if backend is alive
print("🔍 Checking backend health...")
try:
    health = requests.get("http://localhost:8000/health", timeout=5)
    print(f"✅ Backend is healthy: {health.json()}")
except Exception as e:
    print(f"❌ Health check failed: {e}")
    exit(1)

# Now test the humanize endpoint
test_text = """# Introduction

Artificial intelligence has become increasingly prevalent. Furthermore, the development of robust systems requires attention."""

payload = {
    "text": test_text,
    "mode": "Basic"
}

print("\n📤 Sending humanize request...")
try:
    start = time.time()
    response = requests.post(
        "http://localhost:8000/api/humanize",
        json=payload,
        timeout=30
    )
    elapsed = time.time() - start
    print(f"✅ Response received in {elapsed:.2f}s")
    result = response.json()
    print(f"Output: {result['humanized_text'][:100]}...")
except Exception as e:
    print(f"❌ Error: {e}")
