import sys
sys.path.append('backend')

from core.humanizer import AIHumanizer

print("🧪 Testing Local Model...\n")

# Initialize with local model
humanizer = AIHumanizer(use_local_model=True)

# Test text
test_text = "The research demonstrates that machine learning algorithms significantly outperform traditional statistical methods."

print(f"Input: {test_text}\n")
print("Processing... (may take 10-30 seconds on CPU)\n")

# Run humanization
result = humanizer.humanize(test_text, mode="Basic")

print(f"Output: {result}\n")
print("✅ Test complete!")
