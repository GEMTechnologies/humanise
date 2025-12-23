"""Test enhanced humanization with perplexity and clause reordering"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from core.humanizer import AIHumanizer

text = """Section 185 of the Labour Relations Act establishes the fundamental right not to be unfairly dismissed. The statutory definition encompasses various forms of termination, ranging from employer failure to renew contracts to constructive dismissal. Furthermore, Section 188 codifies the dual requirements for a fair dismissal, mandating that any termination must be for a substantively fair reason and must follow a procedurally fair process."""

print("=" * 60)
print("ORIGINAL TEXT:")
print(text)
print()

h = AIHumanizer()

print("=" * 60)
print("ENHANCED HUMANIZED OUTPUTS (Strategy 3 - Most Aggressive):")
print("=" * 60)

for i in range(3):
    print(f"\n--- Run {i+1} ---")
    result = h._rule_based_academic_humanize(text, 3)
    print(result)
    print()

print("=" * 60)
print("Copy any of the outputs above and test on GPTZero!")
print("=" * 60)
