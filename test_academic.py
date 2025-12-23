#!/usr/bin/env python
"""Test Academic Thesis Mode with Advanced (API-based) humanization"""
import asyncio
import sys
import os
sys.path.insert(0, 'backend')

# Check for API key
if not os.getenv('DEEPSEEK_API_KEY'):
    print("⚠️  WARNING: DEEPSEEK_API_KEY not set. Using mock test.")
    print("Set environment variable: set DEEPSEEK_API_KEY=sk-...")
    print("\nTesting Basic mode instead (no API required):")

from core.humanizer import AIHumanizer

async def test():
    humanizer = AIHumanizer()
    
    # Legal document text that should be academic-only
    text = """# Legal Analysis: Employment Rights

The research demonstrates that employment law significantly impacts worker protection. Furthermore, wrongful termination cases reveal important patterns in litigation backlogs. The evidence indicates that court delays substantially affect access to justice for dismissed employees.

## Key Findings

- Finding 1: Court backlogs show critical processing delays
- Finding 2: The analysis indicates systemic inefficiencies  
- Finding 3: Worker protection requires expedited proceedings

## Conclusion

The data shows that legal protections prove ineffective when delayed. Moreover, these findings suggest that procedural reforms are essential for ensuring substantive rights."""

    print("="*70)
    print("INPUT TEXT:")
    print("="*70)
    print(text)
    print("\n" + "="*70)
    print("TESTING: Advanced Mode + Academic Thesis Mode (academic=True)")
    print("="*70 + "\n")
    
    try:
        if os.getenv('DEEPSEEK_API_KEY'):
            result = await humanizer.humanize(text, mode="Advanced", tone="academic", academic=True)
            print("OUTPUT:")
            print(result)
        else:
            print("Testing Basic mode instead (API key required for Advanced):")
            result = await humanizer.humanize(text, mode="Basic", tone="academic", academic=False)
            print("OUTPUT:")
            print(result)
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test())
