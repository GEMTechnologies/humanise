import re
import uuid

class CitationProtector:
    def __init__(self):
        # Regex patterns for ALL common citation styles
        self.patterns = [
            r'\[\d+(?:,\s*\d+)*\]',                          # IEEE/Numbered: [1], [1, 2]
            r'\[\d+-\d+\]',                                   # Range: [1-5]
            r'\([A-Za-z][A-Za-z\s&.-]+,\s*\d{4}[a-z]?\)',    # APA/Harvard: (Smith, 2020)
            r'\([A-Za-z][A-Za-z\s&.-]+\s+et\s+al\.,\s*\d{4}\)',  # Et al: (Smith et al., 2020)
            r'\([A-Za-z][A-Za-z\s&.-]+\s+\d{4}[a-z]?\)',     # No comma: (Smith 2020)
            r'[A-Za-z][A-Za-z\s&.-]+\s+\(\d{4}[a-z]?\)',     # Name (Year): Smith (2020)
            r'\b[A-Z][a-z]+\s+et\s+al\.\s+\(\d{4}\)',        # Et al outside: Smith et al. (2020)
            r'\(\d{4}\)',                                     # Year only: (2020)
            r'<sup>\d+</sup>',                                # Superscript HTML: <sup>1</sup>
            r'\^\d+',                                         # Caret superscript: ^1
        ]

    def protect(self, text: str) -> tuple[str, dict]:
        """
        Replaces citations with safe placeholders.
        Returns: (protected_text, placeholder_map)
        """
        placeholders = {}
        protected_text = text

        for pattern in self.patterns:
            matches = re.finditer(pattern, protected_text)
            # Iterate in reverse to avoid messing up indices if we were doing index-based replacement
            # But regex sub is easier if unique placeholders
            # Let's do a simple pass
            
            # We need to find all unique matches first to avoid double replacement issues
            found = set(re.findall(pattern, protected_text))
            
            for citation in found:
                if citation not in placeholders.values():
                    # Create a unique, "safe" placeholder that AI won't mangle
                    # MUST NOT use underscores (_) as they get stripped by markdown cleaner
                    pid = f"[CIT-{uuid.uuid4().hex[:8]}]"
                    placeholders[pid] = citation
                    protected_text = protected_text.replace(citation, pid)
        
        return protected_text, placeholders

    def restore(self, text: str, placeholders: dict) -> str:
        """
        Restores citations from placeholders.
        Robustly handles cases where AI might have stripped brackets or modified the wrapper.
        """
        restored_text = text
        
        # 1. Try exact replacement first (fastest/safest)
        for pid, citation in placeholders.items():
            if pid in restored_text:
                restored_text = restored_text.replace(pid, citation)
        
        # 2. If citations still missing, try to find by ID part
        # pid format is "[CIT-HEXCODE]" -> we want HEXCODE
        remaining_placeholders = {
            pid: cit for pid, cit in placeholders.items() 
            if cit not in restored_text  # only if not already restored
        }
        
        if remaining_placeholders:
            import re
            # Extract IDs from remaining placeholders
            # map ID -> citation
            id_map = {}
            for pid, citation in remaining_placeholders.items():
                # Extract the 8-char hex code: [CIT-12345678] -> 12345678
                match = re.search(r'([a-f0-9]{8})', pid)
                if match:
                    code = match.group(1)
                    id_map[code] = citation
            
            # Now search text for these codes, possibly with different wrapping
            # Look for "CIT" followed by the code, maybe with/without hyphens/brackets
            # Pattern: CIT[-_ ]?CODE or just CODE
            for code, citation in id_map.items():
                # Regex to find this specific code with loose boundaries
                # Matches: CIT12345678, CIT-12345678, CIT_12345678, [CIT-12345678]
                # CASE INSENSITIVE for the "cit" part
                fuzzy_pattern = re.compile(r'(?:\[?CIT[-_ ]?)?' + re.escape(code) + r'\]?', re.IGNORECASE)
                
                restored_text = fuzzy_pattern.sub(citation, restored_text)

        return restored_text

citation_protector = CitationProtector()
