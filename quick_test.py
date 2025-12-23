#!/usr/bin/env python
"""Quick test of academic mode output"""
import asyncio
import sys
sys.path.insert(0, 'backend')

from core.humanizer import AIHumanizer

async def test():
    humanizer = AIHumanizer()
    
    # Short test text
    text = """The research demonstrates that employment law significantly impacts worker protection. Furthermore, wrongful termination cases reveal important patterns in litigation backlogs."""
    
    print("=" * 70)
    print("INPUT:")
    print("=" * 70)
    print(text)
    print("\n" + "=" * 70)
    print("TESTING: Advanced Mode + Academic=True")
    print("=" * 70)
    print()
    
    result = await humanizer.humanize(text, mode="Advanced", tone="academic", academic=True)
    
    print("\n" + "=" * 70)
    print("OUTPUT:")
    print("=" * 70)
    print(result)
    print()
    
    # Check for bad patterns
    bad_patterns = ["Right?", "like", "basically", "I mean", "you know", "kind of", "sort of", 
                    "it's", "we're", "don't", "can't", "mess with", "stuff"]
    
    print("\n" + "=" * 70)
    print("QUALITY CHECK:")
    print("=" * 70)
    found_issues = []
    for pattern in bad_patterns:
        if pattern.lower() in result.lower():
            found_issues.append(pattern)
    
    if found_issues:
        print("FAIL - Found casual language:", ", ".join(found_issues))
    else:
        print("PASS - No casual language detected")
        print("Output is formal and academic")

if __name__ == "__main__":
    asyncio.run(test())
