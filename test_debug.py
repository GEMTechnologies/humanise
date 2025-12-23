#!/usr/bin/env python
"""Test paragraph structure preservation - Detail"""
import asyncio
import sys
sys.path.insert(0, 'backend')

from core.humanizer import AIHumanizer

async def test():
    humanizer = AIHumanizer()
    
    text = """# Heading One

Paragraph one content here.

## Heading Two

- Point A
- Point B

Paragraph two after bullets."""
    
    print("=== INPUT ===")
    print(repr(text))
    print("\n=== BASIC MODE ===")
    result = await humanizer.humanize(text, mode="Basic", tone="academic", academic=False)
    print(repr(result))
    print("\n=== VISUAL OUTPUT ===")
    print(result)

if __name__ == "__main__":
    asyncio.run(test())
