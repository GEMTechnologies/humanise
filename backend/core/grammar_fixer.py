"""
Grammar Post-Processor
Fixes common grammar issues created by aggressive humanization
"""

import re
from typing import List


class GrammarFixer:
    """
    Fixes grammar issues that can arise from aggressive text transformation.
    """
    
    def fix_all(self, text: str) -> str:
        """Apply all grammar fixes."""
        result = text
        
        # Fix 1: Lowercase sentence starters
        result = self._fix_sentence_starts(result)
        
        # Fix 2: Double capitals after starters
        result = self._fix_double_capitals(result)
        
        # Fix 3: Empty parentheses
        result = self._fix_empty_parentheses(result)
        
        # Fix 4: Misplaced parentheticals
        result = self._fix_parenthetical_placement(result)
        
        # Fix 5: Multiple spaces
        result = self._fix_multiple_spaces(result)
        
        # Fix 6: Fragment sentences starting with lowercase
        result = self._fix_fragment_starts(result)
        
        # Fix 7: Broken parentheticals (parenthetical with capital after comma)
        result = self._fix_broken_parentheticals(result)
        
        # Fix 8: Fragment sentence joining
        result = self._join_fragments(result)
        
        # Fix 9: Double punctuation
        result = self._fix_double_punctuation(result)
        
        # Fix 10: Double words (The The, that that)
        result = self._fix_double_words(result)
        
        # Fix 11: Broken verb phrases (serve as gaining -> are gaining)
        result = self._fix_broken_verbs(result)
        
        # Fix 12: Pattern breaker errors (stands as that -> is that)
        result = self._fix_pattern_errors(result)
        
        return result
    
    def _fix_double_words(self, text: str) -> str:
        """Fix doubled words like 'The The' or 'that that'."""
        import re
        # Fix double words (case insensitive for the first, preserve case)
        result = re.sub(r'\b([Tt]he)\s+[Tt]he\b', r'\1', text)
        result = re.sub(r'\b([Tt]hat)\s+[Tt]hat\b', r'\1', result)
        result = re.sub(r'\b([Aa])\s+[Aa]\b', r'\1', result)
        result = re.sub(r'\b([Ii]s)\s+[Ii]s\b', r'\1', result)
        result = re.sub(r'\b([Aa]nd)\s+[Aa]nd\b', r'\1', result)
        return result
    
    def _fix_broken_verbs(self, text: str) -> str:
        """Fix broken verb phrases like 'serve as gaining' -> 'are gaining'."""
        import re
        # Fix common broken patterns
        patterns = [
            (r'\bserve as gaining\b', 'are gaining'),
            (r'\bserves as gaining\b', 'is gaining'),
            (r'\bstands as that\b', 'is that'),
            (r'\bremains that\b', 'is that'),
            (r'\bThe reality stands as that\b', 'The reality is that'),
            (r'\bThe reality remains that\b', 'The reality is that'),
        ]
        result = text
        for pattern, replacement in patterns:
            result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
        return result
    
    def _fix_pattern_errors(self, text: str) -> str:
        """Fix common errors from pattern breaking."""
        import re
        patterns = [
            (r'\. [a-z]', lambda m: '. ' + m.group()[-1].upper()),  # Lowercase after period
            (r'\?\s+[a-z]', lambda m: '? ' + m.group()[-1].upper()),  # Lowercase after ?
            (r'!\s+[a-z]', lambda m: '! ' + m.group()[-1].upper()),  # Lowercase after !
        ]
        result = text
        for pattern, replacement in patterns:
            if callable(replacement):
                result = re.sub(pattern, replacement, result)
            else:
                result = re.sub(pattern, replacement, result)
        return result
    
    def _fix_broken_parentheticals(self, text: str) -> str:
        """Fix parentheticals that break at wrong spots like ', one could argue, Ranging'."""
        import re
        # Find pattern: , parenthetical_phrase, Capital_word
        pattern = r',\s*(one could argue|in essence|at least in theory|as mentioned|importantly|in practice|notably),\s*([A-Z])'
        result = re.sub(
            pattern,
            lambda m: ', ' + m.group(2).lower(),  # Remove parenthetical, lowercase the word
            text,
            flags=re.IGNORECASE
        )
        return result
    
    def _join_fragments(self, text: str) -> str:
        """Join fragment sentences that shouldn't be standalone."""
        import re
        # Find patterns like ". Must follow" or ". Should follow" and join with previous
        fragment_patterns = [
            (r'\.\s+Must\s+', ' and must '),
            (r'\.\s+Should\s+', ' and should '),
            (r'\.\s+Needs\s+to\s+', ' and needs to '),
            (r'\.\s+Ranging\s+', ', ranging '),
            (r'\.\s+Including\s+', ', including '),
            # Starter + ranging patterns
            (r'\.\s+Essentially,\s+ranging\s+', ', essentially ranging '),
            (r'\.\s+In essence,\s+ranging\s+', ', in essence ranging '),
            (r'\.\s+Fundamentally,\s+ranging\s+', ', fundamentally ranging '),
        ]
        
        result = text
        for pattern, replacement in fragment_patterns:
            result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
        
        return result
    
    def _fix_double_punctuation(self, text: str) -> str:
        """Fix double punctuation like .,"""
        import re
        result = re.sub(r'\.+,', ',', text)
        result = re.sub(r',+\.', '.', result)
        result = re.sub(r'\.+\.', '.', result)
        result = re.sub(r',+,', ',', result)
        return result
    
    def _fix_sentence_starts(self, text: str) -> str:
        """Ensure sentences start with capital letters."""
        # After period, exclamation, question mark followed by space
        result = re.sub(
            r'([.!?])\s+([a-z])',
            lambda m: m.group(1) + ' ' + m.group(2).upper(),
            text
        )
        return result
    
    def _fix_double_capitals(self, text: str) -> str:
        """Fix patterns like 'In a sense, The' -> 'In a sense, the'."""
        # Common starters that should be followed by lowercase
        starters = [
            "In a sense,", "Put simply,", "In effect,", "Here,",
            "Essentially,", "Interestingly,", "In practice,",
            "At its core,", "As it stands,", "The reality is that",
            "What this means is", "Looking at this,", "Fundamentally,",
            "To some extent,", "In essence,",
        ]
        
        result = text
        for starter in starters:
            # Find starter followed by space and capital letter
            pattern = re.escape(starter) + r'\s+([A-Z])([a-z])'
            result = re.sub(
                pattern,
                lambda m: starter + ' ' + m.group(1).lower() + m.group(2),
                result
            )
        
        return result
    
    def _fix_empty_parentheses(self, text: str) -> str:
        """Remove empty parentheses () that shouldn't be there."""
        # Remove () that are empty or just have whitespace
        result = re.sub(r'\(\s*\)', '', text)
        # Clean up any double spaces created
        result = re.sub(r'\s+', ' ', result)
        return result
    
    def _fix_parenthetical_placement(self, text: str) -> str:
        """Fix parentheticals that break phrases like 'sets (note) up'."""
        # Pattern: word (parenthetical) word where the two words form a phrasal verb
        phrasal_verbs = [
            ("sets", "up"), ("set", "up"), ("sets", "out"), ("set", "out"),
            ("points", "out"), ("point", "out"), ("looks", "at"), ("look", "at"),
            ("deals", "with"), ("deal", "with"), ("calls", "for"), ("call", "for"),
        ]
        
        result = text
        for verb, particle in phrasal_verbs:
            # Find pattern like "verb (anything) particle"
            pattern = rf'\b{verb}\s*\([^)]+\)\s*{particle}\b'
            match = re.search(pattern, result, re.IGNORECASE)
            if match:
                # Extract the parenthetical
                full_match = match.group()
                paren_match = re.search(r'\([^)]+\)', full_match)
                if paren_match:
                    paren = paren_match.group()
                    # Move parenthetical after the phrasal verb
                    fixed = f"{verb} {particle} {paren}"
                    result = result[:match.start()] + fixed + result[match.end():]
        
        return result
    
    def _fix_multiple_spaces(self, text: str) -> str:
        """Remove extra spaces."""
        # Multiple spaces to single
        result = re.sub(r' +', ' ', text)
        # Space before punctuation
        result = re.sub(r'\s+([.,;:!?])', r'\1', result)
        return result
    
    def _fix_fragment_starts(self, text: str) -> str:
        """Fix fragment sentences that start with lowercase after a period."""
        # Find patterns like ". word" where word is lowercase but not a special case
        skip_words = ['i.e.', 'e.g.', 'etc.', 'et al.']
        
        result = text
        
        # Split by sentence endings and process
        parts = re.split(r'([.!?]\s+)', result)
        fixed_parts = []
        
        for i, part in enumerate(parts):
            if i > 0 and i % 2 == 0:  # This is text after a sentence ending
                if part and part[0].islower():
                    # Check if it's not a special case
                    is_special = any(part.lower().startswith(sw.lower()) for sw in skip_words)
                    if not is_special:
                        part = part[0].upper() + part[1:]
            fixed_parts.append(part)
        
        return ''.join(fixed_parts)


# Global instance
grammar_fixer = GrammarFixer()


if __name__ == "__main__":
    # Test cases
    test_cases = [
        "In a sense, The statutory definition contains various forms.",
        "This is a test. should start with capital.",
        "The function sets (importantly) up the framework.",
        "Here is text with () empty parentheses.",
        "Multiple   spaces   here.",
    ]
    
    print("=" * 60)
    print("GRAMMAR FIXER TEST")
    print("=" * 60)
    
    for test in test_cases:
        print(f"Input:  {test}")
        print(f"Output: {grammar_fixer.fix_all(test)}")
        print()
