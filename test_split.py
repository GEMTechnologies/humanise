#!/usr/bin/env python
"""Test paragraph detection"""
import sys
sys.path.insert(0, 'backend')

text = """# Heading One

This is the first paragraph with some important content. The research shows significant findings here.

## Heading Two

- Bullet point 1
- Bullet point 2
- Bullet point 3

Another paragraph after the bullets. Furthermore, this demonstrates critical insights.

Final paragraph: The conclusion indicates substantial progress."""

print("SPLIT BY \\n\\n:")
paragraphs = text.split('\n\n')
for i, para in enumerate(paragraphs):
    print(f"\nParagraph {i}:")
    print(f"Content: {repr(para[:50])}")
    print(f"Starts with #: {para.strip().startswith('#')}")
    print(f"Starts with -: {para.strip().startswith('-')}")
