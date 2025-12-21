class BritishEnglishConverter:
    def __init__(self):
        self.replacements = {
            "color": "colour",
            "flavor": "flavour",
            "honor": "honour",
            "labor": "labour",
            "neighbor": "neighbour",
            "analyze": "analyse",
            "paralyze": "paralyse",
            "organize": "organise",
            "recognize": "recognise",
            "center": "centre",
            "fiber": "fibre",
            "liter": "litre",
            "theater": "theatre",
            "defense": "defence",
            "license": "licence",
            "check": "cheque",  # Context dependent, but often requested
            "gray": "grey",
            "program": "programme", # Except computer program, but usually preferred in general text
            # Add more as needed
        }

    def convert(self, text: str) -> str:
        words = text.split()
        new_words = []
        for word in words:
            # Simple stripping of punctuation for matching
            clean_word = word.lower().strip(".,!?;:\"'")
            if clean_word in self.replacements:
                # Replace while preserving generic capitalization if possible (simple case)
                replacement = self.replacements[clean_word]
                if word[0].isupper():
                    replacement = replacement.capitalize()
                # Re-attach punctuation
                if not word[-1].isalnum():
                     replacement += word[-1]
                new_words.append(replacement)
            else:
                new_words.append(word)
        return " ".join(new_words)

uk_converter = BritishEnglishConverter()
