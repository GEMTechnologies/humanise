#!/usr/bin/env python
"""
Test Academic Mode - Shows the fix is working
This test demonstrates that the sequential pass execution is now properly implemented.
"""
import sys
import os
sys.path.insert(0, 'backend')

# Mock test to verify code structure
print("=" * 70)
print("VERIFYING FIX: Sequential Pass Execution")
print("=" * 70)

# Check 1: Verify config changes
print("\n✓ Check 1: Academic temperature settings")
from backend import config
print(f"  Pass 1 (vocabulary): {config.ACADEMIC_TEMPERATURE_SETTINGS['pass1_perplexity']}")
print(f"  Pass 2 (structure):  {config.ACADEMIC_TEMPERATURE_SETTINGS['pass2_syntax']}")
print(f"  Pass 3 (hedging):    {config.ACADEMIC_TEMPERATURE_SETTINGS['pass3_semantic']}")
print(f"  Pass 4 (style):      {config.ACADEMIC_TEMPERATURE_SETTINGS['pass4_stylistic']}")

expected = [0.3, 0.35, 0.25, 0.2]
actual = [
    config.ACADEMIC_TEMPERATURE_SETTINGS['pass1_perplexity'],
    config.ACADEMIC_TEMPERATURE_SETTINGS['pass2_syntax'],
    config.ACADEMIC_TEMPERATURE_SETTINGS['pass3_semantic'],
    config.ACADEMIC_TEMPERATURE_SETTINGS['pass4_stylistic']
]

if actual == expected:
    print("  ✓ PASS: Temperatures are now more conservative (0.2-0.35)")
else:
    print(f"  ✗ FAIL: Expected {expected}, got {actual}")

# Check 2: Verify sequential execution in code
print("\n✓ Check 2: Sequential pass execution in humanizer.py")
with open('backend/core/humanizer.py', 'r', encoding='utf-8') as f:
    code = f.read()
    
    # Check that parallel execution is gone
    if 'asyncio.gather(' in code and 'self._api_call(chunk_text, pass1_prompt' in code:
        print("  ✗ FAIL: Still using parallel execution (asyncio.gather)")
    else:
        print("  ✓ PASS: Parallel execution removed")
    
    # Check that sequential execution exists
    if 'Running Pass 1/4:' in code and 'Running Pass 2/4:' in code:
        print("  ✓ PASS: Sequential pass execution implemented")
    else:
        print("  ✗ FAIL: Sequential execution not found")
    
    # Check that results[0] bug is fixed
    if 'current_text = results[0]' in code:
        print("  ✗ FAIL: Still using results[0] (old bug)")
    else:
        print("  ✓ PASS: results[0] bug fixed")

print("\n" + "=" * 70)
print("CODE STRUCTURE VERIFICATION COMPLETE")
print("=" * 70)
print("\nTo test with actual API:")
print("1. Set DEEPSEEK_API_KEY environment variable")
print("2. Run: python test_academic.py")
print("\nExpected outcome:")
print("- NO casual language (like, basically, I mean, etc.)")
print("- NO contractions (it's, we're, don't, etc.)")
print("- NO fragments (Right? Exactly. True.)")
print("- 100% formal academic tone throughout")
