#!/usr/bin/env python
"""Test paragraph structure preservation"""
import asyncio
import sys
sys.path.insert(0, 'backend')

from core.humanizer import AIHumanizer

async def test():
    humanizer = AIHumanizer()
    
    text = """# Heading One

This is the first paragraph with some important content. The research shows significant findings here.

## Heading Two

- Bullet point 1
- Bullet point 2
- Bullet point 3

Another paragraph after the bullets. Furthermore, this demonstrates critical insights.

Final paragraph: The conclusion indicates substantial progress."""
    
    print("INPUT TEXT:")
    print(text)
    print("\n" + "="*60 + "\n")
    
    try:
        print("Testing Basic mode...")
        result = await humanizer.humanize(text, mode="Basic", tone="academic", academic=False)
        print("BASIC RESULT:")
        print(result)
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test())
