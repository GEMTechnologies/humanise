"""
Direct test of thesis mode humanization - run this to verify it works
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from core.humanizer import AIHumanizer

# Test text - typical legal/academic content
TEST_TEXT = """Furthermore, it is suggested that a framework be developed to address these issues comprehensively. The legislation establishes fundamental protections for employees. Moreover, Section 185 demonstrates the significant requirements that must be fulfilled. The methodology indicates substantial findings regarding the implementation of these provisions."""

print("=" * 60)
print("THESIS MODE DIRECT TEST")
print("=" * 60)
print()
print("INPUT TEXT:")
print(TEST_TEXT)
print()
print("=" * 60)

h = AIHumanizer()

for strategy in [1, 2, 3]:
    print(f"\n--- VARIANT {strategy} (Strategy {strategy}) ---")
    result = h._rule_based_academic_humanize(TEST_TEXT, strategy)
    print(result)
    print()
    
    # Show what changed
    input_words = set(TEST_TEXT.lower().split())
    output_words = set(result.lower().split())
    removed = input_words - output_words
    added = output_words - input_words
    print(f"Words REMOVED: {removed}")
    print(f"Words ADDED: {added}")

print()
print("=" * 60)
print("If you see changes above, the humanization IS working.")
print("If output = input, there's a problem.")
print("=" * 60)
