
import unittest
from backend.core.citation_protector import citation_protector

class TestCitationRestoration(unittest.TestCase):
    def test_fuzzy_restoration(self):
        original_text = "This is a test [1]."
        # 1. Protect
        protected, placeholders = citation_protector.protect(original_text)
        print(f"Protected: {protected}")
        print(f"Placeholders: {placeholders}")
        
        # Extract the placeholder ID to simulate AI mangling
        # placeholder format: [CIT-xxxxxxxx]
        import re
        match = re.search(r'\[CIT-([a-f0-9]+)\]', protected)
        if not match:
             self.fail("Could not find protected ID")
        
        id_code = match.group(1)
        
        # 2. Simulate AI mangling (removing brackets, hyphen)
        # User sees: CIT7aff0cdd
        mangled_text = f"This is a test CIT{id_code}."
        print(f"Mangled: {mangled_text}")
        
        # 3. Restore
        restored = citation_protector.restore(mangled_text, placeholders)
        print(f"Restored: {restored}")
        
        self.assertEqual(restored, original_text)

if __name__ == '__main__':
    unittest.main()
