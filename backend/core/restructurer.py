"""
Aggressive Sentence Restructuring Module
This module fundamentally transforms sentence structure to break AI patterns.
"""

import re
import random
from typing import List, Tuple


class SentenceRestructurer:
    """
    Aggressively restructures sentences to break AI detection patterns.
    AI detectors look for:
    - Uniform sentence length
    - Predictable structure (Subject-Verb-Object)
    - Consistent formality
    - Statistical word patterns
    
    This class breaks ALL of these patterns.
    """
    
    def __init__(self):
        # Sentence starters that feel human
        self.HUMAN_STARTERS = [
            "It's worth noting that ",
            "Interestingly, ",
            "In practice, ",
            "Put simply, ",
            "Looking at this, ",
            "Here, ",
            "At its core, ",
            "Essentially, ",
            "In effect, ",
            "As it stands, ",
            "The reality is that ",
            "What this means is ",
        ]
        
        # Parenthetical insertions humans use
        self.PARENTHETICALS = [
            " - a key point - ",
            " (importantly) ",
            " (in practice) ",
            " - notably - ",
            " (as mentioned) ",
            ", in essence, ",
            ", at least in theory, ",
            ", one could argue, ",
        ]
        
        # Sentence endings humans add
        self.HUMAN_ENDINGS = [
            " - a significant consideration.",
            " in this context.",
            " as the case may be.",
            " to some extent.",
            " in practical terms.",
            ", broadly speaking.",
        ]
        
        # Words that break AI patterns (high perplexity)
        # EXPANDED massively for bulky paragraph processing
        self.PATTERN_BREAKERS = {
            # Common AI verbs
            "is": ["remains", "stands as"],
            "are": ["remain", "serve as"],
            "has": ["holds", "maintains"],
            "have": ["hold", "possess"],
            "was": ["remained", "stood as"],
            "were": ["remained", "served as"],
            "must": ["needs to", "should", "ought to"],
            "can": ["may", "is able to", "might"],
            "will": ["is set to", "stands to"],
            "would": ["could", "might"],
            "should": ["ought to", "needs to", "must"],
            # AI-typical verbs
            "noted": ["observed", "found", "remarked"],
            "argued": ["claimed", "contended", "asserted"],
            "found": ["observed", "discovered", "uncovered"],
            "showed": ["revealed", "demonstrated", "displayed"],
            "stated": ["said", "mentioned", "declared"],
            "suggested": ["proposed", "hinted", "implied"],
            "explained": ["described", "outlined", "detailed"],
            "discussed": ["examined", "explored", "considered"],
            "described": ["outlined", "portrayed", "depicted"],
            "presented": ["showed", "offered", "introduced"],
            "reported": ["noted", "mentioned", "stated"],
            "revealed": ["showed", "uncovered", "exposed"],
            "concluded": ["determined", "decided", "found"],
            "identified": ["found", "spotted", "detected"],
            "emphasized": ["stressed", "highlighted", "underlined"],
            "highlighted": ["stressed", "pointed out", "underlined"],
            "observed": ["noticed", "saw", "noted"],
            "examined": ["studied", "reviewed", "analyzed"],
            "analyzed": ["studied", "examined", "reviewed"],
            "investigated": ["studied", "explored", "examined"],
            "evaluated": ["assessed", "judged", "reviewed"],
            "considered": ["viewed", "regarded", "examined"],
            # AI-typical adjectives
            "significant": ["notable", "major", "important"],
            "important": ["key", "crucial", "vital"],
            "various": ["different", "several", "diverse"],
            "specific": ["particular", "certain", "definite"],
            "particular": ["specific", "certain", "individual"],
            "essential": ["vital", "key", "necessary"],
            "critical": ["crucial", "vital", "key"],
            "comprehensive": ["thorough", "complete", "full"],
            "extensive": ["thorough", "wide", "broad"],
            "substantial": ["considerable", "major", "large"],
            "considerable": ["substantial", "major", "notable"],
            "relevant": ["applicable", "pertinent", "related"],
            "appropriate": ["suitable", "proper", "fitting"],
            "effective": ["successful", "useful", "working"],
            "necessary": ["needed", "required", "essential"],
            # AI-typical adverbs
            "significantly": ["notably", "markedly", "considerably"],
            "particularly": ["especially", "specifically", "notably"],
            "specifically": ["particularly", "especially", "precisely"],
            "effectively": ["successfully", "well", "efficiently"],
            "generally": ["usually", "typically", "normally"],
            "typically": ["usually", "normally", "generally"],
            "commonly": ["often", "frequently", "usually"],
            "primarily": ["mainly", "chiefly", "largely"],
            "largely": ["mainly", "mostly", "primarily"],
            "currently": ["now", "presently", "at present"],
            "previously": ["before", "earlier", "formerly"],
            "subsequently": ["later", "then", "afterwards"],
            "consequently": ["therefore", "so", "as a result"],
            "additionally": ["also", "besides", "moreover"],
        }
    
    def restructure(self, text: str, intensity: float = 0.7) -> str:
        """
        Aggressively restructure text to break AI patterns.
        
        Args:
            text: Input text
            intensity: 0.0 to 1.0 - how aggressive to be
        """
        # Split into sentences
        sentences = self._split_sentences(text)
        
        if len(sentences) < 2:
            return self._restructure_single_sentence(text, intensity)
        
        result_sentences = []
        
        for i, sentence in enumerate(sentences):
            if not sentence.strip():
                continue
                
            # DETERMINISTIC transformations based on sentence CONTENT (not random)
            transformed = sentence
            
            # Use hash of sentence content for deterministic but varied selection
            sentence_hash = hash(sentence.strip()[:50]) % 100  # First 50 chars
            
            # 1. Add human starter to every 3rd sentence (based on hash for variety)
            if sentence_hash % 3 == 0 and intensity > 0.3 and not transformed.startswith(tuple(self.HUMAN_STARTERS)):
                # Pick starter based on content hash - different sentences get different starters
                starter_idx = sentence_hash % len(self.HUMAN_STARTERS)
                starter = self.HUMAN_STARTERS[starter_idx]
                if transformed[0].isupper():
                    transformed = starter + transformed[0].lower() + transformed[1:]
                else:
                    transformed = starter + transformed
            
            # 2. Split every 3rd long sentence (deterministic)
            if len(transformed) > 100 and i % 3 == 0 and intensity > 0.2:
                transformed = self._split_long_sentence(transformed)
            
            # 3. Add parenthetical to every 4th long sentence (deterministic)
            if len(transformed) > 60 and i % 4 == 1 and intensity > 0.15:
                transformed = self._add_parenthetical(transformed)
            
            # 4. Always apply pattern-breaking words
            transformed = self._break_patterns(transformed, intensity)
            
            # 5. Add human ending to every 5th sentence (deterministic)
            if i % 5 == 4 and intensity > 0.1:
                transformed = transformed.rstrip('.!?') + self.HUMAN_ENDINGS[i % len(self.HUMAN_ENDINGS)]
            
            result_sentences.append(transformed)
        
        return ' '.join(result_sentences)
    
    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences, preserving citations."""
        # Split on sentence-ending punctuation
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s for s in sentences if s.strip()]
    
    def _restructure_single_sentence(self, sentence: str, intensity: float) -> str:
        """Restructure a single sentence."""
        result = sentence
        
        # Add starter
        if random.random() < intensity and not result.startswith(tuple(self.HUMAN_STARTERS)):
            starter = random.choice(self.HUMAN_STARTERS)
            if result[0].isupper():
                result = starter + result[0].lower() + result[1:]
        
        # Break patterns
        result = self._break_patterns(result, intensity)
        
        return result
    
    def _split_long_sentence(self, sentence: str) -> str:
        """Split a long sentence into shorter ones."""
        # Try splitting at comma
        if ', ' in sentence:
            parts = sentence.split(', ', 1)
            if len(parts) == 2 and len(parts[0]) > 20 and len(parts[1]) > 20:
                first = parts[0].strip()
                if not first.endswith('.'):
                    first += '.'
                second = parts[1].strip()
                if second and second[0].islower():
                    second = second[0].upper() + second[1:]
                return first + ' ' + second
        
        # Try splitting at 'and' or 'which' or 'that'
        for splitter in [' and ', ' which ', ' that ']:
            if splitter in sentence:
                parts = sentence.split(splitter, 1)
                if len(parts) == 2 and len(parts[0]) > 30:
                    first = parts[0].strip()
                    if not first.endswith('.'):
                        first += '.'
                    second = parts[1].strip()
                    if second and second[0].islower():
                        second = second[0].upper() + second[1:]
                    return first + ' ' + second
        
        return sentence
    
    def _add_parenthetical(self, sentence: str) -> str:
        """Add a parenthetical phrase mid-sentence, avoiding citations."""
        # Don't add if sentence has citations
        if '(' in sentence or '[' in sentence:
            return sentence
            
        words = sentence.split()
        if len(words) < 10:  # Need enough words
            return sentence
        
        # Insert after 40-60% of the sentence, but only between full words
        insert_pos = int(len(words) * random.uniform(0.4, 0.6))
        
        # Make sure we're not splitting a phrase
        if insert_pos > 0 and words[insert_pos - 1].endswith(','):
            insert_pos -= 1
        
        parenthetical = random.choice(self.PARENTHETICALS)
        
        result = ' '.join(words[:insert_pos]) + parenthetical + ' '.join(words[insert_pos:])
        return result
    
    def _break_patterns(self, text: str, intensity: float) -> str:
        """Replace common words with pattern-breaking alternatives."""
        result = text
        
        for original, alternatives in self.PATTERN_BREAKERS.items():
            if random.random() < intensity:
                pattern = r'\b' + original + r'\b'
                if re.search(pattern, result, re.IGNORECASE):
                    replacement = random.choice(alternatives)
                    # Only replace first occurrence
                    result = re.sub(pattern, replacement, result, count=1, flags=re.IGNORECASE)
        
        return result
    
    def add_burstiness(self, text: str) -> str:
        """
        Add burstiness by varying sentence length dramatically.
        AI writes uniform sentences. Humans don't.
        """
        sentences = self._split_sentences(text)
        result = []
        
        for i, sentence in enumerate(sentences):
            # Randomly make some sentences very short
            if len(sentence) > 80 and random.random() < 0.3:
                # Split into shorter pieces
                result.append(self._split_long_sentence(sentence))
            # Randomly add a very short comment
            elif random.random() < 0.1:
                short_comments = [
                    "This matters.",
                    "An important point.",
                    "Note this.",
                    "Key here.",
                    "Consider this.",
                ]
                result.append(sentence)
                result.append(random.choice(short_comments))
            else:
                result.append(sentence)
        
        return ' '.join(result)
    
    def transform_voice(self, text: str) -> str:
        """
        Transform voice (Active↔Passive) to bypass GPTZero's word swap detection.
        GPTZero trained against word swapping (Nov 28, 2025), so we change sentence STRUCTURE instead.
        """
        # Common active-to-passive transformations
        voice_transforms = [
            # Active to passive transformations
            (r'\b([A-Z][a-z]+)\s+(?:demonstrates|shows|reveals|indicates)\s+that\b', r'It is demonstrated by \1 that'),
            (r'\b([A-Z][a-z]+)\s+(?:found|discovered|observed)\s+that\b', r'It was found by \1 that'),
            (r'\b([A-Z][a-z]+)\s+(?:argues|claims|contends)\s+that\b', r'It is argued by \1 that'),
            (r'\b([A-Z][a-z]+)\s+(?:suggests|proposes|recommends)\s+that\b', r'It is suggested by \1 that'),
            (r'\bThe study shows\b', 'It is shown by the study'),
            (r'\bThe research indicates\b', 'It is indicated by the research'),
            (r'\bThe findings demonstrate\b', 'It is demonstrated by the findings'),
            # Simpler transformations
            (r'\bThis establishes\b', 'This serves to establish'),
            (r'\bThis provides\b', 'This serves to provide'),
            (r'\bThis ensures\b', 'This serves to ensure'),
        ]
        
        result = text
        for pattern, replacement in voice_transforms:
            # Only transform first occurrence for subtlety
            result = re.sub(pattern, replacement, result, count=1, flags=re.IGNORECASE)
        
        return result
    
    def inject_self_corrections(self, text: str) -> str:
        """
        Inject self-correction phrases that humans use but AI rarely does.
        These break GPTZero's pattern detection.
        """
        self_corrections = [
            (r'\. This means ', '. That is to say, this means '),
            (r'\. In other words,', '. Or, put another way,'),
            (r'\. Specifically,', '. To be more specific,'),
            (r'\. For example,', '. To illustrate,'),
            (r', which is', ' (which is'),
            (r'significant', 'significant (if not crucial)'),
        ]
        
        result = text
        # Apply only one self-correction per text to keep it subtle
        for pattern, replacement in self_corrections:
            if re.search(pattern, result, re.IGNORECASE):
                result = re.sub(pattern, replacement, result, count=1, flags=re.IGNORECASE)
                break
        
        return result
    
    def full_bypass(self, text: str, intensity: float = 0.5) -> str:
        """
        Full GPTZero bypass combining all techniques.
        """
        result = text
        
        # 1. Voice transformation (structural change)
        result = self.transform_voice(result)
        
        # 2. Self-correction injection (human pattern)
        result = self.inject_self_corrections(result)
        
        # 3. Standard restructuring
        result = self.restructure(result, intensity)
        
        return result


# Global instance
restructurer = SentenceRestructurer()


if __name__ == "__main__":
    test_text = """Section 185 of the Labour Relations Act establishes the fundamental right not to be unfairly dismissed. The statutory definition encompasses various forms of termination, ranging from employer failure to renew contracts to constructive dismissal. Furthermore, Section 188 codifies the dual requirements for a fair dismissal, mandating that any termination must be for a substantively fair reason and must follow a procedurally fair process."""
    
    print("=" * 60)
    print("ORIGINAL:")
    print(test_text)
    print()
    print("=" * 60)
    print("RESTRUCTURED (70% intensity):")
    print(restructurer.restructure(test_text, 0.7))
    print()
    print("=" * 60)
    print("RESTRUCTURED (90% intensity):")
    print(restructurer.restructure(test_text, 0.9))
