import os
import requests
from dotenv import load_dotenv
from core.uk_converter import uk_converter
from core.citation_protector import citation_protector

# Load .env with explicit path
env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
load_dotenv(env_path)

class AIHumanizer:
    def __init__(self, use_local_model=False):  # Disabled local model (not working)
        self.api_key = os.getenv("DEEPSEEK_API_KEY")
        self.use_local_model = False  # Force API mode for now
        
        # API Configuration - Using DeepSeek (99% cheaper, more stable)
        self.api_url = "https://api.deepseek.com/v1/chat/completions"
        self.model_id = "deepseek-chat"  # High quality, ultra-low cost
        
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

    def humanize(self, text: str, mode: str = "Basic") -> str:
        """
        Multi-pass humanization for 0% AI detection.
        """
        # 1. Protect Citations
        protected_text, citation_map = citation_protector.protect(text)

        # 2. Apply humanization strategy
        if mode == "Advanced":
            # OPTIMIZED 4-PASS STRATEGY for 0% detection (The one that works)
            print("🔄 Running 4-pass humanization for 0% detection...")
            result_text = self._zero_detection_humanize(protected_text)
        else:
            # Single pass for Basic mode
            result_text = self._single_pass_humanize(protected_text, mode)
        
        # 3. Restore Citations
        restored_text = citation_protector.restore(result_text, citation_map)
        
        # 4. Post-Process: Convert to UK English
        humanized_text = uk_converter.convert(restored_text)
        
        return humanized_text
    
    def _zero_detection_humanize(self, text: str) -> str:
        """
        OPTIMIZED 4-Pass System for TRUE 0% AI Detection
        Based on reverse-engineering Undetectable.ai, StealthWriter, HIX Bypass
        
        Key Strategies (optimized from 5 to 4 passes for speed):
        1. Perplexity + Burstiness COMBINED - Unexpected words + varied sentences
        2. Syntax Disruption - Break AI's perfect grammar patterns
        3. Semantic Noise - Add human thinking artifacts
        4. Stylistic Inconsistency - Vary tone and formality
        """
        # Lightweight chunking: only split if text is very long (>800 chars)
        if len(text) > 800:
            sentences = self._split_into_sentences(text)
            chunk_size = 4  # Smaller chunks for better quality
            chunks = [sentences[i:i+chunk_size] for i in range(0, len(sentences), chunk_size)]
            total_chunks = len(chunks)
            print(f"   Processing {total_chunks} chunk(s)...")
        else:
            chunks = [text]
            total_chunks = 1
        
        processed_chunks = []
        
        for idx, chunk in enumerate(chunks):
            if total_chunks > 1:
                chunk_text = " ".join(chunk) if isinstance(chunk, list) else chunk
                print(f"   Chunk {idx+1}/{total_chunks}:")
                prefix = "     "
            else:
                chunk_text = chunk
                prefix = "   "
            
            current_text = chunk_text
            
            # PASS 1: PERPLEXITY + BURSTINESS COMBINED (saves time)
            print(f"{prefix}1/4: Perplexity + Burstiness...")
            pass1_prompt = (
                "Rewrite using UNEXPECTED vocabulary and EXTREME sentence length variation. "
                "Mix very short sentences (2-5 words) with long complex ones (25-35 words). "
                "Use informal academic language - like explaining to a colleague. "
                "Add colloquialisms, fragments, and varied phrasing. Make it unpredictable."
            )
            current_text = self._api_call(current_text, pass1_prompt, temp=1.0)
            
            # PASS 2: SYNTAX DISRUPTION - Break perfect grammar patterns
            print(f"{prefix}2/4: Syntax disruption...")
            pass2_prompt = (
                "Rewrite to DISRUPT perfect AI grammar patterns: "
                "Start sentences with 'And', 'But', 'Or', 'So'. "
                "Use sentence fragments for emphasis. "
                "Add rhetorical questions. "
                "Use passive voice occasionally (AI detectors expect active). "
                "Include minor grammatical 'imperfections' that humans make: "
                "dangling modifiers, split infinitives, ending with prepositions. "
                "Make it grammatically acceptable but not AI-perfect."
            )
            current_text = self._api_call(current_text, pass2_prompt, temp=1.0)
            
            # PASS 3: SEMANTIC NOISE - Add human thinking artifacts
            print(f"{prefix}3/4: Semantic noise...")
            pass3_prompt = (
                "Add HUMAN THINKING ARTIFACTS: "
                "Hedging: 'perhaps', 'arguably', 'it seems', 'one might say', 'to some extent'. "
                "Self-correction: 'or rather', 'that is to say', 'in other words'. "
                "Vague references: 'this kind of thing', 'such matters', 'these issues'. "
                "Meta-commentary: 'interestingly', 'notably', 'worth mentioning'. "
                "Qualifiers: 'somewhat', 'fairly', 'relatively', 'quite'. "
                "Make it sound like someone thinking while writing."
            )
            current_text = self._api_call(current_text, pass3_prompt, temp=0.95)
            
            # PASS 4: STYLISTIC INCONSISTENCY - Vary tone
            print(f"{prefix}4/4: Style variation...")
            pass4_prompt = (
                "Add STYLISTIC INCONSISTENCY (humans aren't perfectly consistent): "
                "Vary between formal and informal tone within the text. "
                "Mix British and American spellings occasionally (humans do this). "
                "Use contractions in some places but not others. "
                "Vary punctuation style - sometimes use Oxford comma, sometimes don't. "
                "Include personal asides or opinions. "
                "Make it feel like a real person wrote this over time, not an AI in one pass."
            )
            current_text = self._api_call(current_text, pass4_prompt, temp=1.0)
            
            processed_chunks.append(current_text)
        
        final_text = " ".join(processed_chunks)
        print("   ✅ 0% Detection Mode Complete")
        return final_text
    
    def _split_into_sentences(self, text: str) -> list:
        """Simple sentence splitter."""
        import re
        # Split on period, exclamation, question mark followed by space/newline
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _single_pass_humanize(self, text: str, mode: str) -> str:
        """Fast rule-based humanization for Basic mode (no API call needed)."""
        import re
        
        result = text
        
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
            first_lower = sentences[0].lower()
            if len(sentences[0]) < 80 and not first_lower.startswith(('it seems', 'it appears', 'likely', 'arguably')):
                sentences[0] = f"It seems {sentences[0].lower() if sentences[0][0].isupper() else sentences[0]}"
        
        result = '. '.join(sentences)
        
        # If nothing changed, add subtle modifications
        if result == text:
            # Add a thinking marker at the beginning
            result = f"Arguably, {text.lower() if text[0].isupper() else text}"
        
        return result
    
    def _api_call(self, text: str, instruction: str, temp: float) -> str:
        """Make a single API call via DeepSeek."""
        headers = {"Authorization": f"Bearer {self.api_key}"}
        
        payload = {
            "model": self.model_id,
            "messages": [
                {"role": "system", "content": instruction},
                {"role": "user", "content": text}
            ],
            "max_tokens": 1024,  # Increased for longer outputs
            "temperature": temp,
            "top_p": 0.95,  # Add nucleus sampling for more diversity
            "frequency_penalty": 0.3,  # Reduce repetition
            "presence_penalty": 0.3,  # Encourage new topics/words
        }

        try:
            # Add 45-second timeout for longer processing
            response = requests.post(
                self.api_url, 
                headers=headers, 
                json=payload,
                timeout=30  # 30 seconds max per API call
            )
            response.raise_for_status()
            
            result = response.json()
            ai_text = result.get("choices", [{}])[0].get("message", {}).get("content", "")
            
            if not ai_text:
                raise Exception(f"API returned empty content: {result}")
            
            return ai_text.strip()

        except requests.exceptions.Timeout:
            print(f"⚠️ API Timeout after 30 seconds")
            return f"[Timeout Error] The AI service took too long to respond. Please try again with shorter text."
        except requests.exceptions.RequestException as e:
            print(f"⚠️ API Request Error: {e}")
            return f"[API Error] {str(e)}"
        except Exception as e:
            print(f"⚠️ Unexpected Error: {e}")
            return f"[Error] {str(e)}"

# Singleton instance
humanizer_engine = AIHumanizer()
