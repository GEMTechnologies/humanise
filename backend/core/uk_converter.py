class BritishEnglishConverter:
    def __init__(self):
        self.replacements = {
            # -or → -our
            "color": "colour",
            "colors": "colours",
            "colored": "coloured",
            "flavor": "flavour",
            "flavors": "flavours",
            "honor": "honour",
            "honors": "honours",
            "honored": "honoured",
            "labor": "labour",
            "labors": "labours",
            "labored": "laboured",
            "neighbor": "neighbour",
            "neighbors": "neighbours",
            "favor": "favour",
            "favors": "favours",
            "favorable": "favourable",
            "behavior": "behaviour",
            "behaviors": "behaviours",
            "behavioral": "behavioural",
            "endeavor": "endeavour",
            "endeavors": "endeavours",
            "harbor": "harbour",
            "harbors": "harbours",
            "humor": "humour",
            "rumor": "rumour",
            "rumors": "rumours",
            "vigor": "vigour",
            "savior": "saviour",
            
            # -ize → -ise
            "analyze": "analyse",
            "analyzed": "analysed",
            "analyzes": "analyses",
            "analyzing": "analysing",
            "paralyze": "paralyse",
            "paralyzed": "paralysed",
            "organize": "organise",
            "organized": "organised",
            "organizes": "organises",
            "organizing": "organising",
            "organization": "organisation",
            "organizations": "organisations",
            "recognize": "recognise",
            "recognized": "recognised",
            "recognizes": "recognises",
            "recognizing": "recognising",
            "realize": "realise",
            "realized": "realised",
            "realizes": "realises",
            "realizing": "realising",
            "emphasize": "emphasise",
            "emphasized": "emphasised",
            "emphasizes": "emphasises",
            "emphasizing": "emphasising",
            "prioritize": "prioritise",
            "prioritized": "prioritised",
            "criticize": "criticise",
            "criticized": "criticised",
            "characterize": "characterise",
            "characterized": "characterised",
            "utilize": "utilise",
            "utilized": "utilised",
            "utilizes": "utilises",
            "utilizing": "utilising",
            "maximize": "maximise",
            "minimize": "minimise",
            "optimize": "optimise",
            "standardize": "standardise",
            "specialize": "specialise",
            "specialized": "specialised",
            "legalize": "legalise",
            "formalize": "formalise",
            "formalized": "formalised",
            "centralize": "centralise",
            "decentralize": "decentralise",
            "harmonize": "harmonise",
            "summarize": "summarise",
            "summarized": "summarised",
            
            # -er → -re
            "center": "centre",
            "centers": "centres",
            "centered": "centred",
            "fiber": "fibre",
            "fibers": "fibres",
            "liter": "litre",
            "liters": "litres",
            "meter": "metre",
            "meters": "metres",
            "theater": "theatre",
            "theaters": "theatres",
            "somber": "sombre",
            "caliber": "calibre",
            
            # -ense → -ence
            "defense": "defence",
            "defenses": "defences",
            "offense": "offence",
            "offenses": "offences",
            "license": "licence",
            "licenses": "licences",
            "licensed": "licenced",
            "pretense": "pretence",
            
            # -og → -ogue
            "catalog": "catalogue",
            "catalogs": "catalogues",
            "dialog": "dialogue",
            "dialogs": "dialogues",
            "analog": "analogue",
            
            # Other common differences
            "gray": "grey",
            "grays": "greys",
            "program": "programme",
            "programs": "programmes",
            "programmed": "programmed",  # Same for computers
            "check": "cheque",  # Financial context
            "checks": "cheques",
            "judgment": "judgement",
            "judgments": "judgements",
            "acknowledgment": "acknowledgement",
            "fulfill": "fulfil",
            "fulfills": "fulfils",
            "fulfilled": "fulfilled",
            "fulfillment": "fulfilment",
            "enrollment": "enrolment",
            "installment": "instalment",
            "skillful": "skilful",
            "willful": "wilful",
            "traveled": "travelled",
            "traveling": "travelling",
            "traveler": "traveller",
            "canceled": "cancelled",
            "canceling": "cancelling",
            "labeled": "labelled",
            "labeling": "labelling",
            "modeled": "modelled",
            "modeling": "modelling",
            "counselor": "counsellor",
            "counselors": "counsellors",
            "canceled": "cancelled",
            "toward": "towards",
            "afterward": "afterwards",
            "forward": "forwards",
            "backward": "backwards",
            # Add more as needed
        }

    def convert(self, text: str) -> str:
        """Convert to British English while preserving formatting and paragraph structure."""
        # Split by paragraph to preserve double newlines
        paragraphs = text.split('\n\n')
        converted_paragraphs = []
        
        for paragraph in paragraphs:
            # Process each paragraph
            words = paragraph.split()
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
            converted_paragraphs.append(" ".join(new_words))
        
        # Rejoin paragraphs with double newlines to preserve structure
        return "\n\n".join(converted_paragraphs)

uk_converter = BritishEnglishConverter()
