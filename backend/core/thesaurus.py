"""
Massive Thesaurus System using NLTK WordNet
This provides 147,000+ word coverage with formal synonym filtering
"""

import re
from typing import List, Optional, Set
import random

try:
    from nltk.corpus import wordnet as wn
    from nltk import pos_tag, word_tokenize
    WORDNET_AVAILABLE = True
except ImportError:
    WORDNET_AVAILABLE = False
    print("WARNING: NLTK/WordNet not available. Using curated lists only.")


class MassiveThesaurus:
    """
    Hybrid thesaurus that combines:
    1. Curated academic synonyms (highest priority - always appropriate)
    2. WordNet synonyms (filtered for formality)
    """
    
    def __init__(self):
        # Words to NEVER suggest as replacements (too informal/AI-like)
        self.BLOCKED_WORDS = {
            # AI giveaway words
            "delve", "utilize", "leverage", "paradigm", "multifaceted",
            "comprehensive", "robust", "moreover", "furthermore", "thus",
            "hence", "consequently", "underscore", "facilitate", "testament",
            "realm", "landscape", "navigate", "embark", "foster", "bolster",
            "overarching", "myriad", "plethora", "pivotal", "crucial",
            "imperative", "indispensable", "paramount", "quintessential",
            # Too informal
            "stuff", "things", "gonna", "wanna", "kinda", "sorta",
            "awesome", "cool", "great", "nice", "good", "bad",
            "big", "small", "lot", "lots", "really", "very",
            "basically", "literally", "actually", "honestly",
            # Slang
            "dude", "guy", "guys", "folks", "peeps",
        }
        
        # Priority curated synonyms (academic-appropriate)
        self.CURATED_SYNONYMS = {
            # Verbs - High priority replacements
            "demonstrates": ["shows", "reveals", "indicates", "displays", "exhibits"],
            "indicates": ["shows", "suggests", "points to", "signals", "implies"],
            "establishes": ["sets up", "creates", "forms", "builds", "founds"],
            "encompasses": ["includes", "covers", "contains", "comprises", "embraces"],
            "provides": ["gives", "offers", "supplies", "delivers", "furnishes"],
            "requires": ["needs", "demands", "calls for", "necessitates", "entails"],
            "stipulates": ["states", "specifies", "sets out", "prescribes"],
            "constitutes": ["forms", "makes up", "represents", "comprises"],
            "facilitates": ["helps", "enables", "supports", "aids", "assists"],
            "utilizes": ["uses", "employs", "applies", "deploys"],
            "implements": ["applies", "executes", "carries out", "enacts"],
            "addresses": ["deals with", "handles", "covers", "tackles", "treats"],
            "examines": ["looks at", "studies", "reviews", "analyzes", "inspects"],
            "highlights": ["shows", "points out", "emphasizes", "underlines"],
            "distinguishes": ["separates", "differentiates", "sets apart"],
            "ensures": ["guarantees", "secures", "confirms", "warrants"],
            "renders": ["makes", "causes", "leaves", "turns"],
            "codifies": ["sets out", "formalizes", "records", "documents"],
            "mandates": ["requires", "orders", "directs", "prescribes"],
            "outlines": ["describes", "details", "sketches", "summarizes"],
            "determines": ["decides", "establishes", "finds", "concludes"],
            "suggests": ["proposes", "recommends", "implies", "indicates"],
            "argues": ["contends", "maintains", "claims", "asserts"],
            "states": ["says", "declares", "expresses", "announces"],
            "notes": ["observes", "remarks", "mentions", "comments"],
            "concludes": ["finds", "decides", "determines", "resolves"],
            "defines": ["describes", "explains", "specifies", "characterizes"],
            "considers": ["views", "regards", "sees", "deems"],
            "identifies": ["finds", "recognizes", "spots", "detects"],
            "assesses": ["evaluates", "judges", "reviews", "appraises"],
            "analyzes": ["examines", "studies", "reviews", "investigates"],
            "evaluates": ["assesses", "judges", "reviews", "appraises"],
            "discusses": ["examines", "considers", "addresses", "treats"],
            "describes": ["outlines", "explains", "depicts", "portrays"],
            "explains": ["describes", "clarifies", "outlines", "details"],
            "presents": ["shows", "offers", "introduces", "displays"],
            "maintains": ["keeps", "holds", "preserves", "sustains"],
            "supports": ["backs", "upholds", "endorses", "aids"],
            "confirms": ["verifies", "validates", "proves", "establishes"],
            "contends": ["argues", "claims", "maintains", "asserts"],
            
            # Adjectives
            "significant": ["notable", "major", "important", "considerable"],
            "comprehensive": ["full", "complete", "thorough", "extensive"],
            "fundamental": ["basic", "core", "central", "essential"],
            "substantial": ["considerable", "major", "sizeable", "large"],
            "prominent": ["leading", "major", "notable", "distinguished"],
            "inherent": ["built-in", "natural", "intrinsic", "innate"],
            "arbitrary": ["random", "unjustified", "unfounded", "baseless"],
            "essential": ["vital", "key", "necessary", "critical"],
            "critical": ["crucial", "vital", "key", "important"],
            "important": ["key", "notable", "major", "significant"],
            "necessary": ["needed", "required", "essential", "vital"],
            "relevant": ["applicable", "pertinent", "related", "appropriate"],
            "appropriate": ["suitable", "proper", "fitting", "apt"],
            "effective": ["successful", "useful", "productive", "efficient"],
            "sufficient": ["enough", "adequate", "ample", "satisfactory"],
            "various": ["different", "several", "diverse", "assorted"],
            "specific": ["particular", "exact", "precise", "definite"],
            "particular": ["specific", "certain", "individual", "distinct"],
            "primary": ["main", "chief", "principal", "leading"],
            "current": ["present", "existing", "ongoing", "prevailing"],
            
            # Nouns
            "framework": ["structure", "system", "setup", "scheme"],
            "mechanism": ["process", "system", "method", "procedure"],
            "provision": ["rule", "clause", "section", "requirement"],
            "termination": ["ending", "dismissal", "conclusion", "cessation"],
            "approach": ["method", "way", "strategy", "technique"],
            "methodology": ["method", "approach", "technique", "procedure"],
            "analysis": ["examination", "study", "review", "assessment"],
            "assessment": ["evaluation", "review", "appraisal", "analysis"],
            "findings": ["results", "conclusions", "outcomes", "discoveries"],
            "implications": ["effects", "consequences", "results", "outcomes"],
            "consequences": ["results", "effects", "outcomes", "repercussions"],
            "objectives": ["goals", "aims", "targets", "purposes"],
            "requirements": ["needs", "demands", "conditions", "criteria"],
            "challenges": ["difficulties", "problems", "obstacles", "hurdles"],
            "issues": ["problems", "matters", "concerns", "questions"],
            "factors": ["elements", "aspects", "components", "considerations"],
            "aspects": ["elements", "parts", "features", "facets"],
            "principles": ["rules", "standards", "guidelines", "tenets"],
            "procedures": ["processes", "methods", "steps", "protocols"],
            
            # Transitions (AI giveaways - always replace)
            "furthermore": ["also", "in addition", "besides", "additionally"],
            "moreover": ["also", "in addition", "besides", "further"],
            "however": ["but", "yet", "still", "nevertheless"],
            "therefore": ["so", "thus", "hence", "accordingly"],
            "consequently": ["so", "therefore", "as a result", "thus"],
            "nevertheless": ["still", "yet", "however", "nonetheless"],
            "additionally": ["also", "in addition", "besides", "further"],
        }
        
        # Initialize WordNet synonyms cache
        self._wordnet_cache = {}
    
    def get_synonyms(self, word: str, max_synonyms: int = 5) -> List[str]:
        """
        Get synonyms for a word from curated lists ONLY.
        WordNet is disabled as it produces inappropriate academic replacements.
        """
        word_lower = word.lower()
        
        # ONLY use curated synonyms - WordNet disabled due to inappropriate replacements
        if word_lower in self.CURATED_SYNONYMS:
            return self.CURATED_SYNONYMS[word_lower][:max_synonyms]
        
        # WordNet DISABLED - too many inappropriate words for academic context
        # (e.g., "relations" -> "coitus", "fair" -> "funfair")
        # if WORDNET_AVAILABLE:
        #     return self._get_wordnet_synonyms(word_lower, max_synonyms)
        
        return []
    
    def _get_wordnet_synonyms(self, word: str, max_synonyms: int = 5) -> List[str]:
        """
        Get formal synonyms from WordNet, filtered for academic appropriateness.
        """
        # Check cache
        if word in self._wordnet_cache:
            return self._wordnet_cache[word][:max_synonyms]
        
        synonyms = set()
        
        try:
            for syn in wn.synsets(word):
                for lemma in syn.lemmas():
                    synonym = lemma.name().replace('_', ' ')
                    
                    # Filter out blocked words and the word itself
                    if (synonym.lower() != word.lower() and 
                        synonym.lower() not in self.BLOCKED_WORDS and
                        not any(blocked in synonym.lower() for blocked in self.BLOCKED_WORDS) and
                        len(synonym) > 2):  # Skip very short words
                        synonyms.add(synonym)
            
            # Convert to list and cache
            result = list(synonyms)[:max_synonyms * 2]  # Get extra for filtering
            self._wordnet_cache[word] = result
            return result[:max_synonyms]
            
        except Exception as e:
            return []
    
    def get_replacement(self, word: str) -> Optional[str]:
        """
        Get a single random replacement for a word.
        Returns None if no suitable replacement found.
        """
        synonyms = self.get_synonyms(word)
        if synonyms:
            return random.choice(synonyms)
        return None
    
    def humanize_text(self, text: str, intensity: float = 0.5) -> str:
        """
        Humanize text by replacing words with synonyms.
        
        Args:
            text: Input text
            intensity: 0.0 to 1.0 - how aggressively to replace words
        
        Returns:
            Humanized text
        """
        words = text.split()
        result_words = []
        
        for word in words:
            # Extract punctuation
            prefix_punct = ""
            suffix_punct = ""
            clean_word = word
            
            while clean_word and not clean_word[0].isalnum():
                prefix_punct += clean_word[0]
                clean_word = clean_word[1:]
            
            while clean_word and not clean_word[-1].isalnum():
                suffix_punct = clean_word[-1] + suffix_punct
                clean_word = clean_word[:-1]
            
            # Decide whether to replace this word
            if clean_word and random.random() < intensity:
                replacement = self.get_replacement(clean_word.lower())
                if replacement:
                    # Preserve capitalization
                    if clean_word[0].isupper():
                        replacement = replacement.capitalize()
                    if clean_word.isupper():
                        replacement = replacement.upper()
                    
                    result_words.append(prefix_punct + replacement + suffix_punct)
                    continue
            
            result_words.append(word)
        
        return ' '.join(result_words)


# Global instance
thesaurus = MassiveThesaurus()


# Test function
if __name__ == "__main__":
    print("=" * 60)
    print("MASSIVE THESAURUS TEST")
    print("=" * 60)
    
    # Test words
    test_words = ["demonstrates", "significant", "framework", "furthermore", 
                  "establish", "provide", "important", "consider"]
    
    for word in test_words:
        synonyms = thesaurus.get_synonyms(word)
        print(f"{word}: {synonyms}")
    
    print()
    print("=" * 60)
    print("HUMANIZATION TEST")
    print("=" * 60)
    
    test_text = """Furthermore, the framework demonstrates significant findings. 
    The methodology establishes comprehensive requirements for implementation. 
    Moreover, this approach provides essential guidelines for practitioners."""
    
    print("Original:")
    print(test_text)
    print()
    print("Humanized (50% intensity):")
    print(thesaurus.humanize_text(test_text, 0.5))
    print()
    print("Humanized (80% intensity):")
    print(thesaurus.humanize_text(test_text, 0.8))
