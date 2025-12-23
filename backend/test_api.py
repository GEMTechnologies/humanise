import requests
import time
import sys

def test_humanizer():
    url = "http://localhost:8000/api/humanize"
    
    # Input with US spelling and Citations
    input_text = (
        "The computer program was designed to analyze the behavior of the data center. "
        "As stated by (Smith et al., 2023), the color of the output was mostly gray. "
        "We allow the system to recognize patterns [12]."
    )
    
    print(f"--- TEST START ---")
    print(f"Input: {input_text}")

    # Test Basic Mode
    print("\n1. Testing BASIC Mode...")
    payload_basic = {"text": input_text, "mode": "Basic"}
    try:
        response = requests.post(url, json=payload_basic)
        response.raise_for_status()
        print(f"Basic Output: {response.json()['humanized_text']}")
    except Exception as e:
        print(f"Basic Mode Failed: {e}")

    # Test Advanced Mode
    print("\n2. Testing ADVANCED Mode...")
    payload_adv = {"text": input_text, "mode": "Advanced"}
    try:
        response = requests.post(url, json=payload_adv)
        response.raise_for_status()
        print(f"Advanced Output: {response.json()['humanized_text']}")
    except Exception as e:
        print(f"Advanced Mode Failed: {e}")
            
    print(f"------------------")

    try:
        response = requests.post(url, json={"text": input_text})
        if response.status_code == 200:
            data = response.json()
            result = data['humanized_text']
            print(f"Output: {result}")
            print(f"------------------")
            
            # success checks
            if "(Smith et al., 2023)" in result:
                print("✅ Citation (Smith et al., 2023) PRESERVED")
            else:
                print("❌ Citation (Smith et al., 2023) LOST/MANGLED")
                
            if "[12]" in result:
                 print("✅ Citation [12] PRESERVED")
            else:
                 print("❌ Citation [12] LOST/MANGLED")
                 
            if "analyse" in result or "behaviour" in result or "colour" in result or "grey" in result:
                print("✅ UK English Detected (analyse/behaviour/colour/grey)")
            else:
                print("⚠️ UK English conversion checks might have failed (or AI reworded completely)")
                
        else:
            print(f"❌ Error: Status {response.status_code}")
            print(response.text)
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to localhost:8000. Is the backend running?")
        print("Run 'cd backend && ./start.sh' in a terminal.")

if __name__ == "__main__":
    test_humanizer()
