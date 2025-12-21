import re
import uuid

class CitationProtector:
    def __init__(self):
        # Regex patterns for common citation styles
        self.patterns = [
            r'\[\d+(?:,\s*\d+)*\]',              # IEEE/Numbered: [1], [1, 2]
            r'\([A-Za-z\s&.-]+,\s*\d{4}[a-z]?\)' # APA/Harvard: (Smith, 2020), (Doe & Lee, 2021a)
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
                    # Create a unique, "safe" placeholder that AI won't mangle (hopefully)
                    # Using a simple alphanumeric code
                    pid = f"__CIT_{uuid.uuid4().hex[:8]}__"
                    placeholders[pid] = citation
                    protected_text = protected_text.replace(citation, pid)
        
        return protected_text, placeholders

    def restore(self, text: str, placeholders: dict) -> str:
        """
        Restores citations from placeholders.
        """
        restored_text = text
        for pid, citation in placeholders.items():
            restored_text = restored_text.replace(pid, citation)
        return restored_text

citation_protector = CitationProtector()
