#!/usr/bin/env python3
"""
Test the humanizer API directly to see if Advanced mode works
"""
import requests
import time

API_URL = "http://localhost:8000/api/humanize"

test_text = """Sudan's post-independence history has been defined by cyclical conflicts. The first civil war erupted in 1955."""

print("="*60)
print("Testing BASIC mode...")
print("="*60)

start = time.time()
response = requests.post(API_URL, json={"text": test_text, "mode": "Basic"})
elapsed = time.time() - start

print(f"Status: {response.status_code}")
print(f"Time: {elapsed:.2f}s")
print(f"Response: {response.json()['humanized_text'][:100]}...")

print("\n" + "="*60)
print("Testing ADVANCED mode...")
print("="*60)

start = time.time()
response = requests.post(API_URL, json={"text": test_text, "mode": "Advanced"})
elapsed = time.time() - start

print(f"Status: {response.status_code}")
print(f"Time: {elapsed:.2f}s")
print(f"Response: {response.json()['humanized_text'][:100]}...")

print("\n✅ Test complete!")
