import os
import asyncio
import ssl
import certifi
import re
from dotenv import load_dotenv
from .uk_converter import uk_converter
from .citation_protector import citation_protector
from .cache import cache_manager, cached_response
from .thesaurus import thesaurus
from .restructurer import restructurer
from .grammar_fixer import grammar_fixer
import config

# Load .env with explicit path
env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
load_dotenv(env_path)

class AIHumanizer:
    def __init__(self, use_local_model=False):  # Disabled local model (not working)
        self.api_key = os.getenv("DEEPSEEK_API_KEY")
        self.use_local_model = False  # Force API mode for now
        
        # API Configuration - Using DeepSeek (99% cheaper, more stable)
        self.api_url = config.DEEPSEEK_API_URL
        self.model_id = config.DEEPSEEK_MODEL
        
        if not self.api_key:
            print("WARNING: DEEPSEEK_API_KEY not found in backend/.env")
    
    def _load_local_model(self):
        """Load the trained T5 model from disk."""
        try:
            from transformers import T5ForConditionalGeneration, T5Tokenizer
            
            print(f"📂 Loading model from {self.local_model_path}...")
            self.tokenizer = T5Tokenizer.from_pretrained(self.local_model_path)
            self.model = T5ForConditionalGeneration.from_pretrained(self.local_model_path)
            
            # Move to GPU if available
            import torch
            if torch.cuda.is_available():
                self.model = self.model.cuda()
                print("✓ Using GPU for inference")
            
            return True
        except Exception as e:
            print(f"✗ Failed to load local model: {e}")
            return False

    # @cached_response  # DISABLED: Caching was returning old results - now process every request fresh
    async def humanize(self, text: str, mode: str = "Basic", tone: str = "neutral", academic: bool = False) -> str:
        """
        Multi-pass humanization for minimal AI detection.
        
        FIXES (Latest):
        - Variants are now DIFFERENT: Academic variant (temp 0.4-0.5) vs Professional (0.5-0.65) vs Conversational (0.65-0.8)
        - Streaming: Frontend sends all 3 requests in parallel, updates UI as each completes (not waiting for all 3)
        - Markdown cleanup: Removes ALL * # ` ~ _ formatting completely
        - Paragraph preservation: EXACT input paragraph count preserved in output
        - Sub-headings: Detected (lines starting with #) and preserved without processing
        - Detection rate: Lowered temps (0.04-0.8 instead of 0.1-0.95) for academic mode
        
        tone options:
            - "academic" (formal, professional, low AI detection)
            - "professional" (business-appropriate, moderate detection evasion)
            - "casual" (conversational, higher variation)
            - "neutral" (balanced humanization)
        
        academic: If True, uses ultra-conservative thesis-appropriate settings (lowest temps)
        """
        # Count original paragraphs for preservation
        original_paragraph_count = len([p for p in text.split('\n\n') if p.strip()])
        
        # 1. Protect Citations
        protected_text, citation_map = citation_protector.protect(text)

        # 2. Apply humanization strategy
        if mode == "Advanced":
            # OPTIMIZED 4-PASS STRATEGY for 0% detection (The one that works)
            print(f"[4-PASS] Running humanization ({'academic thesis' if academic else tone} tone)...")
            result_text = await self._zero_detection_humanize(protected_text, tone=tone, academic=academic)
        else:
            # Single pass for Basic mode
            result_text = self._single_pass_humanize(protected_text, mode)
        
        # 3. Restore Citations
        restored_text = citation_protector.restore(result_text, citation_map)
        
        # 4. Strip any markdown formatting that AI might have added
        cleaned_text = self._strip_markdown_formatting(restored_text)
        
        # 5. Post-Process: Convert to UK English
        humanized_text = uk_converter.convert(cleaned_text)
        
        # 6. Verify paragraph count matches original
        final_paragraph_count = len([p for p in humanized_text.split('\n\n') if p.strip()])
        if final_paragraph_count != original_paragraph_count:
            print(f"⚠️ WARNING: Paragraph count mismatch! Original: {original_paragraph_count}, Final: {final_paragraph_count}")
        
        return humanized_text
    
    async def _zero_detection_humanize(self, text: str, tone: str = "neutral", academic: bool = False) -> str:
        """
        4-Pass humanization - PRESERVES PARAGRAPH STRUCTURE EXACTLY
        """
        # Smart paragraph detection
        # If user pastes from a source with single newlines, we need to treat '\n' as paragraph break
        # provided there are no '\n\n'.
        separator = '\n\n'
        if text.count('\n\n') == 0 and text.count('\n') > 0:
            separator = '\n'
            original_paragraphs = text.split('\n')
        else:
            original_paragraphs = text.split('\n\n')
            
        paragraph_count = len(original_paragraphs)
        
        processed_paragraphs = []
        
        for para_idx, paragraph in enumerate(original_paragraphs):
            if not paragraph.strip():
                # Preserve empty paragraphs
                processed_paragraphs.append(paragraph)
                continue
            
            # Check if paragraph is a heading (starts with # or is very short)
            is_heading = paragraph.strip().startswith('#')
            
            if is_heading:
                # Don't process headings, just preserve them
                processed_paragraphs.append(paragraph)
                continue
            
            # For regular paragraphs, chunk if very long
            if len(paragraph) > 1000:
                sentences = self._split_into_sentences(paragraph)
                chunks = [" ".join(sentences[i:i+3]) for i in range(0, len(sentences), 3)]
            else:
                chunks = [paragraph]
            
            processed_chunks = []
            
            for chunk in chunks:
                if academic:
                    print(f"[DEBUG] ACADEMIC MODE: chunk_len={len(chunk)} tone='{tone}'")
                    # ACADEMIC MODE STRATEGIES
                    # We need 3 distinct approaches to prevent identical variants and lower detection.
                    # We use a simple hash of the chunk to deterministically rotate strategies if tone is just "academic",
                    # or allow explicit sub-modes if passed.
                    
                    # Strategy 1: The "Strict Copy Editor" (Safest, Preservation Focus)
                    # Strategy 2: The "Structural Academic" (Combines/Splits sentences - BEST for Detection)
                    # Strategy 3: The "Flow Specialist" (Focus on transitions and rhythm)
                    
                    # Cycle strategies based on paragraph index to ensure variety across the document
                    # OR use random if we want variants to be different for same text.
                    # Since frontend requests 3 variants, we want them to use Strat 1, 2, 3 respectively.
                    # But here we are inside chunk loop.
                    # We will assume randomness/variance is handled by the 'tone' or 'instruction' nonce,
                    # BUT we explicitly vary the prompts here.
                    
                    if tone == "academic_v1":
                        strategy = 1
                    elif tone == "academic_v2":
                        strategy = 2
                    elif tone == "academic_v3":
                        strategy = 3
                    else:
                        import random
                        strategy = random.choice([1, 2, 3])
                    
                    # CHAINED VARIANT PROCESSING FOR MAXIMUM HUMANIZATION
                    # V1 = Light processing of original
                    # V2 = Medium processing of V1's output (V1 + V2)
                    # V3 = Heavy processing of V2's output (V1 + V2 + V3)
                    
                    print(f"[RULE-BASED CHAINED] Strategy {strategy} for tone '{tone}'")
                    
                    if strategy == 1:
                        # V1: Light processing of original
                        result = self._rule_based_academic_humanize(chunk, 1)
                    elif strategy == 2:
                        # V2: Process original with V1, then process again with V2
                        v1_result = self._rule_based_academic_humanize(chunk, 1)
                        result = self._rule_based_academic_humanize(v1_result, 2)
                    else:
                        # V3: Chain all three - V1 → V2 → V3 (most humanized)
                        v1_result = self._rule_based_academic_humanize(chunk, 1)
                        v2_result = self._rule_based_academic_humanize(v1_result, 2)
                        result = self._rule_based_academic_humanize(v2_result, 3)
                    
                    processed_chunks.append(result)
                    continue  # Skip the API calls below
                else:
                    # Create 3 different variants by varying tone/strictness
                    variant_idx = para_idx % 3
                    if variant_idx == 0:
                        # Variant 1: Academic
                        pass1 = "Academic style: Replace AI markers, use sophisticated vocabulary, formal structure. Maintain precision."
                        pass2 = "Academic flow: Vary structure formally. Use scholarly transitions. Mix active/passive professionally."
                        pass3 = "Academic hedging: Use 'research suggests', 'evidence indicates', 'appears that'. Professional scholarly tone."
                        pass4 = "Academic consistency: Formal throughout. No casual language. Suitable for research document."
                        temps = [0.45, 0.5, 0.4, 0.35]  # Lower academic variant
                    elif variant_idx == 1:
                        # Variant 2: Professional
                        pass1 = "Professional style: Replace AI words, vary structure, add business expressions. Maintain clarity."
                        pass2 = "Professional flow: Break patterns naturally. Use business transitions. Mix active/passive for business."
                        pass3 = "Professional hedging: Use 'appears', 'data suggests', 'analysis indicates'. Business-appropriate tone."
                        pass4 = "Professional consistency: Business tone throughout. Clear and concise. Suitable for professional document."
                        temps = [0.6, 0.65, 0.55, 0.5]  # Moderate professional
                    else:
                        # Variant 3: Conversational
                        pass1 = "Conversational style: Replace AI markers, sound natural, add human expressions. Keep meaning intact."
                        pass2 = "Natural flow: Vary sentence structure naturally. Use friendly transitions. Mix tenses conversationally."
                        pass3 = "Natural hedging: Use 'seems like', 'probably', 'maybe', 'looks like'. Friendly conversational tone."
                        pass4 = "Conversational consistency: Relaxed tone throughout. Natural language. Suitable for friendly discussion."
                        temps = [0.75, 0.8, 0.7, 0.65]  # Higher but still human-like
                
                # Run 4 passes
                result = chunk
                original_word_count = len(chunk.split())
                for pass_idx, (prompt, temp) in enumerate(zip([pass1, pass2, pass3, pass4], temps)):
                    result = await self._api_call(result, prompt, temp=temp, academic=academic)
                
                # LENGTH VALIDATION: Reject outputs that grew too much (AI added content)
                result_word_count = len(result.split())
                if academic and original_word_count > 0:
                    length_ratio = result_word_count / original_word_count
                    if length_ratio > 1.20:  # Output grew by >20%
                        print(f"   ⚠️ LENGTH VIOLATION: Output grew {length_ratio:.1%} - using original chunk")
                        result = chunk  # Fall back to original
                    elif length_ratio < 0.80:  # Output shrank by >20%
                        print(f"   ⚠️ LENGTH VIOLATION: Output shrank {length_ratio:.1%} - using original chunk")
                        result = chunk  # Fall back to original
                
                # THOROUGH markdown cleanup - remove ALL formatting
                result = result.replace('**', '').replace('__', '')
                result = result.replace('*', '').replace('_', '')
                result = result.replace('###', '').replace('##', '').replace('#', '')
                result = result.replace('`', '').replace('~', '')
                result = result.strip()
                processed_chunks.append(result)
            
            # Rejoin chunks of this paragraph
            para_result = " ".join(processed_chunks)
            processed_paragraphs.append(para_result)
        
        # CRITICAL: Rejoin with exact same number of paragraphs
        final_text = "\n\n".join(processed_paragraphs)
        
        # Validate paragraph count is preserved exactly
        output_count = len(final_text.split('\n\n'))
        if output_count == paragraph_count:
            print(f"   [OK] Preserved {paragraph_count} paragraphs exactly")
        else:
            print(f"   ⚠️  Paragraph mismatch: input {paragraph_count} → output {output_count}")
        
        # Apply banned phrase removal for academic mode
        if academic:
            final_text = self._remove_banned_phrases(final_text)
        
        return final_text
    
    def _remove_banned_phrases(self, text: str) -> str:
        """Remove banned AI phrases that might have slipped through."""
        import re
        
        # Get banned phrases from config
        try:
            banned = config.BANNED_AI_PHRASES
        except AttributeError:
            # Fallback list if config doesn't have it
            banned = [
                "delve", "utilize", "leverage", "paradigm", "multifaceted",
                "comprehensive", "robust", "moreover", "furthermore", "thus",
                "hence", "consequently", "in conclusion", "it is worth noting",
                "it should be noted", "notably", "significantly", "importantly",
                "crucially", "essentially", "fundamentally", "underscore",
                "facilitate", "testament", "realm", "landscape", "navigate",
                "embark", "foster", "bolster", "serves as", "functions as",
                "plays a crucial role", "is of paramount importance",
            ]
        
        result = text
        for phrase in banned:
            # Case-insensitive replacement with word boundaries where applicable
            if ' ' in phrase:
                # Multi-word phrase - simple replacement
                pattern = re.compile(re.escape(phrase), re.IGNORECASE)
                result = pattern.sub('', result)
            else:
                # Single word - use word boundaries to avoid partial matches
                pattern = re.compile(r'\b' + re.escape(phrase) + r'\b', re.IGNORECASE)
                # Replace with simpler alternatives where possible
                replacements = {
                    "delve": "look",
                    "utilize": "use",
                    "leverage": "use",
                    "comprehensive": "full",
                    "robust": "strong",
                    "facilitate": "help",
                    "paradigm": "model",
                    "multifaceted": "complex",
                }
                replacement = replacements.get(phrase.lower(), '')
                result = pattern.sub(replacement, result)
        
        # Clean up any double spaces created by removals
        result = re.sub(r' +', ' ', result)
        result = re.sub(r' ([.,;:])', r'\1', result)  # Fix space before punctuation
        
        return result.strip()
    
    def _rule_based_academic_humanize(self, text: str, strategy: int) -> str:
        """
        Pure rule-based humanization - NO AI API calls.
        This is the ONLY way to avoid AI detection since DeepSeek ignores instructions.
        
        Strategy 1: Light touch (swap ~15% of target words)
        Strategy 2: Medium touch (swap ~25% of target words)
        Strategy 3: Heavier touch (swap ~35% of target words)
        """
        import random
        
        # Academic-appropriate synonym pairs (formal -> formal alternative)
        # These maintain academic tone while adding variation
        ACADEMIC_SYNONYMS = {
            # Common academic verbs
            "demonstrates": ["shows", "reveals", "indicates", "displays"],
            "indicates": ["shows", "suggests", "points to", "signals"],
            "establishes": ["sets up", "creates", "forms", "builds"],
            "encompasses": ["includes", "covers", "contains", "comprises"],
            "provides": ["gives", "offers", "supplies", "delivers"],
            "requires": ["needs", "demands", "calls for", "necessitates"],
            "stipulates": ["states", "specifies", "sets out", "requires"],
            "constitutes": ["forms", "makes up", "represents", "comprises"],
            "facilitates": ["helps", "enables", "supports", "aids"],
            "utilizes": ["uses", "employs", "applies", "makes use of"],
            "implements": ["applies", "puts into effect", "carries out", "executes"],
            "addresses": ["deals with", "handles", "covers", "tackles"],
            "examines": ["looks at", "studies", "reviews", "analyzes"],
            "highlights": ["shows", "points out", "emphasizes", "stresses"],
            "distinguishes": ["separates", "differentiates", "sets apart", "tells apart"],
            "ensures": ["makes sure", "guarantees", "secures", "confirms"],
            "renders": ["makes", "causes to be", "turns into", "leaves"],
            "codifies": ["sets out", "formalizes", "records", "documents"],
            "suggested": ["proposed", "recommended", "put forward", "advanced"],
            "developed": ["created", "designed", "built", "formed"],
            "proposed": ["suggested", "recommended", "put forward", "offered"],
            "argued": ["contended", "maintained", "claimed", "asserted"],
            "noted": ["observed", "pointed out", "remarked", "mentioned"],
            "stated": ["said", "declared", "expressed", "mentioned"],
            "concluded": ["found", "determined", "decided", "resolved"],
            "defined": ["described", "explained", "specified", "set out"],
            "considered": ["viewed", "regarded", "seen as", "thought of as"],
            "determined": ["found", "established", "concluded", "decided"],
            "recognized": ["acknowledged", "accepted", "identified", "noted"],
            "identified": ["found", "recognized", "spotted", "detected"],
            "observed": ["noted", "noticed", "saw", "found"],
            "assessed": ["evaluated", "judged", "reviewed", "examined"],
            "analyzed": ["examined", "studied", "reviewed", "investigated"],
            "evaluated": ["assessed", "judged", "reviewed", "appraised"],
            "reviewed": ["examined", "assessed", "looked at", "studied"],
            "investigated": ["examined", "studied", "looked into", "explored"],
            "explored": ["examined", "investigated", "looked into", "studied"],
            "discussed": ["examined", "considered", "talked about", "addressed"],
            "described": ["outlined", "explained", "depicted", "portrayed"],
            "explained": ["described", "clarified", "outlined", "detailed"],
            "illustrated": ["showed", "demonstrated", "depicted", "displayed"],
            "presented": ["showed", "offered", "put forward", "introduced"],
            "introduced": ["presented", "brought in", "put forward", "proposed"],
            "maintained": ["kept", "preserved", "held", "sustained"],
            "supported": ["backed", "upheld", "endorsed", "aided"],
            "confirmed": ["verified", "validated", "proved", "established"],
            "validated": ["confirmed", "verified", "proved", "substantiated"],
            "contended": ["argued", "claimed", "maintained", "asserted"],
            
            # Adjectives
            "significant": ["major", "key", "important", "notable"],
            "comprehensive": ["full", "complete", "thorough", "extensive"],
            "fundamental": ["basic", "core", "central", "essential"],
            "substantial": ["considerable", "major", "large", "sizeable"],
            "systematic": ["organized", "methodical", "structured", "ordered"],
            "prominent": ["leading", "major", "key", "notable"],
            "inherent": ["built-in", "natural", "intrinsic", "essential"],
            "arbitrary": ["random", "unjustified", "unfounded", "baseless"],
            "intolerable": ["unbearable", "unacceptable", "impossible", "insufferable"],
            "heightened": ["increased", "greater", "stronger", "enhanced"],
            "foundational": ["basic", "core", "underlying", "primary"],
            "operational": ["working", "functional", "practical", "running"],
            "essential": ["vital", "crucial", "key", "necessary"],
            "critical": ["crucial", "vital", "key", "essential"],
            "crucial": ["critical", "vital", "key", "essential"],
            "important": ["key", "significant", "major", "notable"],
            "necessary": ["needed", "required", "essential", "vital"],
            "relevant": ["applicable", "pertinent", "related", "appropriate"],
            "appropriate": ["suitable", "proper", "fitting", "right"],
            "effective": ["successful", "useful", "productive", "efficient"],
            "sufficient": ["enough", "adequate", "ample", "satisfactory"],
            "various": ["different", "several", "diverse", "numerous"],
            "specific": ["particular", "certain", "definite", "precise"],
            "particular": ["specific", "certain", "individual", "distinct"],
            "primary": ["main", "chief", "principal", "key"],
            "potential": ["possible", "likely", "prospective", "probable"],
            "current": ["present", "existing", "ongoing", "prevailing"],
            "previous": ["earlier", "prior", "former", "past"],
            "subsequent": ["following", "later", "ensuing", "next"],
            
            # Nouns
            "framework": ["structure", "system", "setup", "arrangement"],
            "mechanism": ["process", "system", "method", "procedure"],
            "provision": ["rule", "clause", "section", "requirement"],
            "termination": ["ending", "dismissal", "cancellation", "conclusion"],
            "compliance": ["adherence", "conformity", "observance", "accordance"],
            "infringement": ["violation", "breach", "breaking", "transgression"],
            "delineation": ["outline", "description", "definition", "specification"],
            "safeguard": ["protection", "security", "defense", "shield"],
            "approach": ["method", "way", "strategy", "technique"],
            "methodology": ["method", "approach", "technique", "procedure"],
            "analysis": ["examination", "study", "review", "assessment"],
            "assessment": ["evaluation", "analysis", "review", "appraisal"],
            "evaluation": ["assessment", "review", "analysis", "appraisal"],
            "findings": ["results", "conclusions", "outcomes", "discoveries"],
            "implications": ["effects", "consequences", "results", "outcomes"],
            "consequences": ["results", "effects", "outcomes", "implications"],
            "outcomes": ["results", "effects", "consequences", "findings"],
            "objectives": ["goals", "aims", "targets", "purposes"],
            "purposes": ["aims", "goals", "objectives", "reasons"],
            "criteria": ["standards", "measures", "benchmarks", "requirements"],
            "requirements": ["needs", "demands", "conditions", "criteria"],
            "challenges": ["difficulties", "problems", "obstacles", "issues"],
            "issues": ["problems", "matters", "concerns", "questions"],
            "concerns": ["issues", "worries", "problems", "matters"],
            "factors": ["elements", "aspects", "components", "considerations"],
            "aspects": ["elements", "parts", "features", "facets"],
            "elements": ["parts", "components", "aspects", "factors"],
            "components": ["parts", "elements", "pieces", "sections"],
            "principles": ["rules", "standards", "guidelines", "fundamentals"],
            "procedures": ["processes", "methods", "steps", "protocols"],
            "processes": ["procedures", "methods", "operations", "systems"],
            
            # Transitions/Connectors - IMPORTANT for AI detection
            "furthermore": ["also", "in addition", "besides", "additionally"],
            "moreover": ["also", "in addition", "besides", "further"],
            "however": ["but", "yet", "still", "nevertheless"],
            "therefore": ["so", "thus", "hence", "consequently"],
            "consequently": ["so", "therefore", "thus", "as a result"],
            "nevertheless": ["still", "yet", "however", "nonetheless"],
            "additionally": ["also", "in addition", "besides", "further"],
            "similarly": ["likewise", "in the same way", "equally", "correspondingly"],
            "conversely": ["on the other hand", "in contrast", "alternatively", "oppositely"],
            
            # Phrases
            "in accordance with": ["following", "under", "as per", "in line with"],
            "with respect to": ["regarding", "about", "concerning", "on"],
            "in relation to": ["regarding", "about", "concerning", "related to"],
            "as a result": ["so", "therefore", "consequently", "thus"],
            "in addition": ["also", "besides", "as well", "plus"],
            "it is suggested": ["we propose", "it is recommended", "the suggestion is", "it is put forward"],
            "it is argued": ["the argument is", "it is contended", "the claim is", "it is maintained"],
            "it is noted": ["we note", "it is observed", "it should be mentioned", "it is worth noting"],
        }
        
        # DETERMINISTIC - Always apply transformations (no randomness)
        # This ensures consistent results every time
        
        result = text
        
        # Apply synonym swaps - ALWAYS replace, use FIRST alternative for consistency
        for original, alternatives in ACADEMIC_SYNONYMS.items():
            # Check if this word exists in the text (case-insensitive)
            pattern = re.compile(r'\b' + re.escape(original) + r'\b', re.IGNORECASE)
            matches = list(pattern.finditer(result))
            
            for match in matches:
                # ALWAYS replace - no probability, no randomness
                replacement = alternatives[0]  # Always use first alternative
                
                # Preserve original capitalization
                if match.group()[0].isupper():
                    replacement = replacement.capitalize()
                
                # Replace this specific occurrence
                result = result[:match.start()] + replacement + result[match.end():]
                
                # Recalculate matches since string length changed
                break  # Only replace first occurrence per word to avoid cascading issues
        
        # PHASE 1b: Massive Thesaurus (WordNet fallback for words not in curated list)
        result = self._apply_massive_thesaurus(result, strategy)
        
        # PHASE 2: Add Burstiness (sentence length variation)
        result = self._add_burstiness(result, strategy)
        
        # PHASE 3: Add Human Imperfections (subtle tone shifts)
        result = self._add_human_touches(result, strategy)
        
        # PHASE 4: Perplexity Injection (unexpected words/phrases)
        result = self._inject_perplexity(result, strategy)
        
        # PHASE 5: Clause Reordering (break AI sentence patterns)
        result = self._reorder_clauses(result, strategy)
        
        # PHASE 6: Sentence Restructuring (REDUCED intensity to prevent corruption)
        # QUALITY over QUANTITY - fewer but cleaner changes
        if strategy == 1:
            intensity = 0.30  # V1: Conservative
        elif strategy == 2:
            intensity = 0.40  # V2: Moderate
        else:
            intensity = 0.50  # V3: Balanced (not maximum)
        result = restructurer.restructure(result, intensity)
        
        # PHASE 7: Voice Transformation (Active↔Passive - bypasses GPTZero's Nov 28 defense)
        # GPTZero specifically trained against word swapping, so we change STRUCTURE instead
        if strategy >= 2:  # Only for V2 and V3
            result = restructurer.transform_voice(result)
        
        # PHASE 8: Self-Correction Injection (human-like clarifications)
        # Humans add "that is to say", "in other words" - AI rarely does
        if strategy == 3:  # Only for V3 (most aggressive)
            result = restructurer.inject_self_corrections(result)
        
        # PHASE 9: Grammar Fixing (clean up any issues from transformations)
        result = grammar_fixer.fix_all(result)
        
        return result
    
    def _apply_massive_thesaurus(self, text: str, strategy: int) -> str:
        """
        Apply massive thesaurus (WordNet-powered) for words not in curated list.
        This provides 147,000+ word coverage.
        """
        import random
        
        # ALL VARIANTS use same high intensity for 0% detection
        intensity = 0.60  # 60% of words for ALL variants
        
        # Words to skip (already handled by curated list or too short)
        skip_words = {
            'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
            'could', 'should', 'may', 'might', 'must', 'can', 'shall',
            'of', 'to', 'in', 'for', 'on', 'with', 'at', 'by', 'from',
            'as', 'into', 'through', 'during', 'before', 'after', 'above',
            'below', 'between', 'under', 'again', 'further', 'then', 'once',
            'and', 'but', 'or', 'nor', 'so', 'yet', 'both', 'either', 'neither',
            'not', 'only', 'own', 'same', 'than', 'too', 'very', 'just',
            'this', 'that', 'these', 'those', 'it', 'its', 'itself',
            'section', 'act', 'law', 'court', 'case', 'article', 'clause',
        }
        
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
            
            # Skip short words, numbers, and common words
            if (len(clean_word) < 4 or 
                clean_word.lower() in skip_words or
                clean_word.isdigit() or
                clean_word.startswith('[') or  # Citations
                random.random() > intensity):
                result_words.append(word)
                continue
            
            # Get replacement from thesaurus
            replacement = thesaurus.get_replacement(clean_word.lower())
            
            if replacement:
                # Preserve capitalization
                if clean_word[0].isupper():
                    replacement = replacement.capitalize()
                if clean_word.isupper():
                    replacement = replacement.upper()
                
                result_words.append(prefix_punct + replacement + suffix_punct)
            else:
                result_words.append(word)
        
        return ' '.join(result_words)
    
    def _inject_perplexity(self, text: str, strategy: int) -> str:
        """
        Inject perplexity - add unexpected words/phrases that AI wouldn't choose.
        This is KEY to beating detectors. AI chooses statistically probable words.
        Humans use unexpected, less common words.
        """
        import random
        
        # BALANCED perplexity injection - not too aggressive
        inject_probability = 0.30  # 30% - cleaner results
        
        # Common words to replace with less predictable alternatives
        PERPLEXITY_SWAPS = {
            # Replace predictable words with less common synonyms
            "important": ["vital", "pivotal", "indispensable", "paramount"],
            "significant": ["noteworthy", "substantial", "consequential", "meaningful"],
            "provides": ["furnishes", "affords", "yields", "confers"],
            "requires": ["necessitates", "entails", "presupposes", "mandates"],
            "establishes": ["institutes", "inaugurates", "founds", "constitutes"],
            "demonstrates": ["evinces", "manifests", "exhibits", "substantiates"],
            "indicates": ["denotes", "signifies", "portends", "bespeaks"],
            "suggests": ["intimates", "implies", "hints", "posits"],
            "shows": ["reveals", "discloses", "illustrates", "evidences"],
            "states": ["articulates", "enunciates", "proclaims", "posits"],
            "includes": ["encompasses", "embraces", "entails", "subsumes"],
            "addresses": ["confronts", "tackles", "grapples with", "contends with"],
            "ensures": ["guarantees", "safeguards", "secures", "warrants"],
            "protects": ["shields", "safeguards", "preserves", "secures"],
            "allows": ["permits", "enables", "authorizes", "empowers"],
            "prevents": ["precludes", "forestalls", "averts", "obviates"],
            "the right": ["the entitlement", "the prerogative", "the privilege"],
            "must be": ["is required to be", "needs to be", "has to be"],
            "is defined": ["is characterized", "is delineated", "is specified"],
        }
        
        result = text
        
        for original, alternatives in PERPLEXITY_SWAPS.items():
            if random.random() < inject_probability:
                pattern = re.compile(r'\b' + re.escape(original) + r'\b', re.IGNORECASE)
                if pattern.search(result):
                    replacement = random.choice(alternatives)
                    # Preserve capitalization
                    match = pattern.search(result)
                    if match and match.group()[0].isupper():
                        replacement = replacement.capitalize()
                    result = pattern.sub(replacement, result, count=1)
        
        return result
    
    def _reorder_clauses(self, text: str, strategy: int) -> str:
        """
        Reorder clauses within sentences to break AI patterns.
        AI tends to write in predictable subject-verb-object order.
        Humans often front clauses or use inverted structures.
        """
        import random
        
        if strategy == 1:
            reorder_probability = 0.15
        elif strategy == 2:
            reorder_probability = 0.25
        else:
            reorder_probability = 0.40
        
        # Split into sentences
        sentences = re.split(r'(?<=[.!?])\s+', text)
        result_sentences = []
        
        for sentence in sentences:
            # Skip short sentences
            if len(sentence) < 50 or random.random() > reorder_probability:
                result_sentences.append(sentence)
                continue
            
            # TECHNIQUE 1: Move ending phrase to beginning
            # "The law provides protection for employees" -> "For employees, the law provides protection"
            if ', ' in sentence and sentence.count(',') == 1:
                parts = sentence.rsplit(', ', 1)
                if len(parts) == 2 and len(parts[1]) > 10 and len(parts[1]) < 50:
                    # Move the last phrase to the front
                    last_phrase = parts[1].rstrip('.!?')
                    main_part = parts[0]
                    if last_phrase[0].islower():
                        last_phrase = last_phrase[0].upper() + last_phrase[1:]
                    if main_part[0].isupper():
                        main_part = main_part[0].lower() + main_part[1:]
                    new_sentence = f"{last_phrase}, {main_part}."
                    result_sentences.append(new_sentence)
                    continue
            
            # TECHNIQUE 2: Add fronted adverbial
            fronters = [
                "In practice, ",
                "As a matter of fact, ",
                "In essence, ",
                "Put simply, ",
                "At its core, ",
                "Fundamentally, ",
            ]
            
            if random.random() < reorder_probability * 0.5:
                fronter = random.choice(fronters)
                # Lowercase the first letter of original sentence
                if sentence[0].isupper():
                    sentence = fronter + sentence[0].lower() + sentence[1:]
                else:
                    sentence = fronter + sentence
            
            result_sentences.append(sentence)
        
        return ' '.join(result_sentences)
    
    def _add_burstiness(self, text: str, strategy: int) -> str:
        """
        Add burstiness - vary sentence lengths like humans do.
        AI writes uniform sentences. Humans mix short and long.
        """
        import random
        
        # Split into sentences
        sentences = re.split(r'(?<=[.!?])\s+', text)
        if len(sentences) < 3:
            return text  # Too short to modify
        
        result_sentences = []
        i = 0
        
        while i < len(sentences):
            sentence = sentences[i]
            
            # Strategy determines how aggressive we are
            if strategy == 1:
                modify_chance = 0.15
            elif strategy == 2:
                modify_chance = 0.25
            else:
                modify_chance = 0.35
            
            # Randomly decide to modify this sentence
            if random.random() < modify_chance and len(sentence) > 50:
                # TECHNIQUE 1: Split a long sentence at a comma or semicolon
                if ',' in sentence and len(sentence) > 80:
                    parts = sentence.split(',', 1)
                    if len(parts) == 2 and len(parts[0]) > 20 and len(parts[1]) > 20:
                        # Make first part a complete sentence
                        first_part = parts[0].strip()
                        if not first_part.endswith('.'):
                            first_part += '.'
                        # Clean up second part
                        second_part = parts[1].strip()
                        if second_part and second_part[0].islower():
                            second_part = second_part[0].upper() + second_part[1:]
                        result_sentences.append(first_part)
                        result_sentences.append(second_part)
                        i += 1
                        continue
            
            # TECHNIQUE 2: Occasionally combine two short sentences
            if (random.random() < modify_chance * 0.5 and 
                i + 1 < len(sentences) and 
                len(sentence) < 60 and 
                len(sentences[i + 1]) < 60):
                combined = sentence.rstrip('.!?') + ', and ' + sentences[i + 1][0].lower() + sentences[i + 1][1:]
                result_sentences.append(combined)
                i += 2
                continue
            
            result_sentences.append(sentence)
            i += 1
        
        return ' '.join(result_sentences)
    
    def _add_human_touches(self, text: str, strategy: int) -> str:
        """
        Add human imperfections - subtle variations that AI doesn't produce.
        """
        import random
        
        result = text
        
        # Determine intensity
        if strategy == 1:
            touch_probability = 0.20
        elif strategy == 2:
            touch_probability = 0.35
        else:
            touch_probability = 0.50
        
        # TECHNIQUE 1: Add parenthetical asides (humans do this, AI rarely does)
        parentheticals = [
            (r'\bimportant\b', 'important (and often overlooked)'),
            (r'\bsignificant\b', 'significant (though not always recognized)'),
            (r'\bcritical\b', 'critical (in practical terms)'),
            (r'\bthe law\b', 'the law (as it stands)'),
            (r'\bthe court\b', 'the court (in this instance)'),
            (r'\bemployees\b', 'employees (and workers more broadly)'),
        ]
        
        for pattern, replacement in parentheticals:
            if random.random() < touch_probability * 0.3:  # Very selective
                result = re.sub(pattern, replacement, result, count=1, flags=re.IGNORECASE)
                break  # Only one parenthetical per text
        
        # TECHNIQUE 2: Add discourse markers humans use
        human_starters = [
            ('This ', 'In practice, this '),
            ('The ', 'Notably, the '),
            ('Section ', 'Under section '),
            ('It is ', 'It is worth noting that it is '),
        ]
        
        if random.random() < touch_probability * 0.4:
            starter = random.choice(human_starters)
            if result.startswith(starter[0]):
                result = starter[1] + result[len(starter[0]):]
        
        # TECHNIQUE 3: Occasionally use contractions (humans do, AI avoids them in formal text)
        if strategy >= 2:  # Only for medium/heavy strategies
            contractions = [
                (r'\bit is\b', "it's"),
                (r'\bdoes not\b', "doesn't"),
                (r'\bcannot\b', "can't"),
                (r'\bwill not\b', "won't"),
                (r'\bdo not\b', "don't"),
            ]
            
            if random.random() < touch_probability * 0.2:  # Very selective
                pattern, replacement = random.choice(contractions)
                result = re.sub(pattern, replacement, result, count=1, flags=re.IGNORECASE)
        
        # TECHNIQUE 4: Add hedging phrases humans use
        hedges = [
            (r'^([A-Z])', r'To some extent, \1'),
            (r'(\. )([A-Z])', r'\1In a sense, \2'),
        ]
        
        if random.random() < touch_probability * 0.15:
            pattern, replacement = random.choice(hedges)
            result = re.sub(pattern, replacement, result, count=1)
        
        return result
    
    def _strip_markdown_formatting(self, text: str) -> str:
        """Remove ALL markdown formatting symbols from text"""
        import re
        # Remove bold/italic markers
        text = text.replace('**', '').replace('__', '')
        text = text.replace('*', '').replace('_', '')
        # Remove headers
        text = text.replace('###', '').replace('##', '').replace('#', '')
        # Remove code/strikethrough
        text = text.replace('`', '').replace('~', '').replace('~~', '')
        # Remove extra spaces that might have been created
        text = re.sub(r' +', ' ', text)  # Multiple spaces → single space
        text = re.sub(r'\n ', '\n', text)  # Space after newline
        text = re.sub(r' \n', '\n', text)  # Space before newline
        return text.strip()
    
    def _split_into_sentences(self, text: str) -> list:
        """Simple sentence splitter."""
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _single_pass_humanize(self, text: str, mode: str) -> str:
        """Fast rule-based humanization for Basic mode (no API call needed).
        Preserves paragraph structure and formatting."""
        
        # PRESERVE STRUCTURE: Process paragraphs separately, then rejoin
        paragraphs = text.split('\n\n')
        processed_paragraphs = []
        
        for paragraph in paragraphs:
            if not paragraph.strip():
                # Preserve empty lines
                processed_paragraphs.append(paragraph)
                continue
            
            # Check if this is a heading or bullet list - preserve exactly
            if paragraph.strip().startswith('#') or paragraph.strip().startswith('-'):
                processed_paragraphs.append(paragraph)
                continue
            
            # Process regular paragraphs only
            result = paragraph
            
            # AI-typical transitions (case-insensitive)
            transitions = {
                r'\bFurthermore,': 'Also,',
                r'\bMoreover,': 'Plus,',
                r'\bAdditionally,': 'And,',
                r'\bSubsequently,': 'Then,',
                r'\bConsequently,': 'So,',
                r'\bHowever,': 'But,',
                r'\bNevertheless,': 'Still,',
                r'\bNonetheless,': 'Even so,',
                r'\bTherefore,': 'So,',
                r'\bThus,': 'So,',
                r'\bHence,': 'So,',
                r'\bIn conclusion,': 'Overall,',
                r'\bIn summary,': 'To sum up,',
            }
            
            for pattern, replacement in transitions.items():
                result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
            
            # AI-typical verbs and phrases (case-sensitive, needs word boundaries)
            verbs = {
                r'\bdemonstrates\b': 'shows',
                r'\bindicates\b': 'suggests',
                r'\breveals\b': 'shows',
                r'\bhighlights\b': 'points out',
                r'\bunderscores\b': 'emphasizes',
                r'\billustrates\b': 'shows',
                r'\bsignifies\b': 'means',
                r'\brepresents\b': 'is',
                r'\bfacilitates\b': 'helps',
                r'\bcontributes to\b': 'helps with',
                r'\butilizes\b': 'uses',
                r'\bemploys\b': 'uses',
                r'\bdemonstrated\b': 'showed',
                r'\bestablishes\b': 'sets up',
                r'\bexhibits\b': 'shows',
            }
            
            for pattern, replacement in verbs.items():
                result = re.sub(pattern, replacement, result)
        
            # Add human thinking markers randomly to make output different
            sentences = result.split('. ')
            if len(sentences) > 0:
                # Add hedging to first sentence if it's a statement
                first_sentence = sentences[0]
                if first_sentence and len(first_sentence) < 80:
                    first_lower = first_sentence.lower()
                    if not first_lower.startswith(('it seems', 'it appears', 'likely', 'arguably')):
                        sentences[0] = f"It seems {first_sentence.lower() if first_sentence and first_sentence[0].isupper() else first_sentence}"
            
            result = '. '.join(sentences)
            
            # If nothing changed, add subtle modifications
            if result == paragraph and paragraph:
                # Add a thinking marker at the beginning
                result = f"Arguably, {paragraph.lower() if paragraph and paragraph[0].isupper() else paragraph}"
            
            processed_paragraphs.append(result)
        
        # REASSEMBLE: Join paragraphs with double newlines to preserve structure
        final_result = "\n\n".join(processed_paragraphs)
        return final_result

    async def _api_call(self, text: str, instruction: str, temp: float, academic: bool = False) -> str:
        """Make a single async API call via DeepSeek with optimized parameters."""
        import aiohttp
        import time
        
        headers = {"Authorization": f"Bearer {self.api_key}"}
        
        # Add timestamp to make each call unique (prevents identical variants)
        timestamp_nonce = int(time.time() * 1000000)  # Microsecond precision
        
        # Use academic settings if in academic mode
        if academic:
            top_p = config.ACADEMIC_TOP_P
            freq_penalty = config.ACADEMIC_FREQUENCY_PENALTY
            pres_penalty = config.ACADEMIC_PRESENCE_PENALTY
            
            # CRITICAL FIX: For academic mode, structure message to FORCE editing behavior
            # Put instructions AND text in USER message to prevent "analysis mode"
            system_msg = "You are a text editor. You receive text and return edited text. Never explain or analyze. Never add commentary. Output ONLY the edited text."
            
            user_msg = f"""INSTRUCTION: {instruction}

===TEXT TO EDIT START===
{text}
===TEXT TO EDIT END===

Output ONLY the edited text below, nothing else:"""
        else:
            top_p = config.TOP_P
            freq_penalty = config.FREQUENCY_PENALTY
            pres_penalty = config.PRESENCE_PENALTY
            system_msg = f"{instruction}\n\n[Request ID: {timestamp_nonce}]"
            user_msg = text
        
        payload = {
            "model": self.model_id,
            "messages": [
                {"role": "system", "content": system_msg},
                {"role": "user", "content": user_msg}
            ],
            "max_tokens": config.MAX_TOKENS,
            "temperature": temp,
            "top_p": top_p,
            "frequency_penalty": freq_penalty,
            "presence_penalty": pres_penalty,
        }

        try:
            # Use aiohttp for async HTTP requests with proper SSL context
            ssl_context = ssl.create_default_context(cafile=certifi.where())
            connector = aiohttp.TCPConnector(ssl=ssl_context)
            async with aiohttp.ClientSession(connector=connector) as session:
                async with session.post(
                    self.api_url,
                    headers=headers,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=config.API_TIMEOUT)
                ) as response:
                    response.raise_for_status()
                    result = await response.json()
                    ai_text = result.get("choices", [{}])[0].get("message", {}).get("content", "")
                    
                    if not ai_text:
                        raise Exception(f"API returned empty content: {result}")
                    
                    if config.LOG_API_CALLS:
                        print(f"   [OK] API call successful ({len(ai_text)} chars)")
                    
                    return ai_text.strip()

        except asyncio.TimeoutError:
            print(f"[WARNING] API Timeout after {config.API_TIMEOUT} seconds")
            return f"[Timeout Error] The AI service took too long to respond. Please try again with shorter text."
        except aiohttp.ClientError as e:
            print(f"[WARNING] API Request Error: {e}")
            return f"[API Error] {str(e)}"
        except Exception as e:
            print(f"[WARNING] Unexpected Error: {e}")
            return f"[Error] {str(e)}"

# Singleton instance
humanizer_engine = AIHumanizer()
