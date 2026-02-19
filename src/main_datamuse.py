"""
Word Translator - Using Datamuse API (Working Alternative)
This version uses the Datamuse API which provides word relationships and synonyms
"""

import urllib.request
import urllib.parse
import json

class WordTranslatorDatamuse:
    """Class to handle word translation using Datamuse API."""
    
    def __init__(self):
        self.base_url = "https://api.datamuse.com/"
        self.cache = {}
    
    def fetch_definitions(self, word: str):
        """Fetch word relationships from Datamuse API."""
        url = f"{self.base_url}words?ml={urllib.parse.quote(word)}"
        
        try:
            req = urllib.request.Request(
                url,
                headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
            )
            response = urllib.request.urlopen(req, timeout=15)
            data = response.read()
            return json.loads(data)
        except Exception as e:
            print(f"Error: {e}")
            return None
    
    def get_meaning(self, word: str):
        """Get simple meaning for a word using synonyms."""
        if word.lower() in self.cache:
            return self.cache[word.lower()]
        
        data = self.fetch_definitions(word)
        if data and len(data) > 0:
            # Get the first result as the primary meaning
            # Filter for nouns to get the main meaning
            for item in data:
                if 'n' in item.get('tags', []):
                    # Found a noun meaning
                    meaning = item.get('word', '')
                    if meaning and meaning != word.lower():
                        self.cache[word.lower()] = meaning
                        return f"(related to) {meaning}"
            
            # If no noun found, return first related word
            if data[0]:
                meaning = data[0].get('word', '')
                self.cache[word.lower()] = meaning
                return f"(related to) {meaning}"
        
        return None
    
    def get_synonyms(self, word: str):
        """Get synonyms for a word."""
        url = f"{self.base_url}words?rel_syn={urllib.parse.quote(word)}"
        
        try:
            req = urllib.request.Request(
                url,
                headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
            )
            response = urllib.request.urlopen(req, timeout=15)
            data = response.read()
            return json.loads(data)
        except Exception as e:
            print(f"Error: {e}")
            return None


def main():
    """Main function."""
    translator = WordTranslatorDatamuse()
    
    print("=== Word Translator (Datamuse API) ===")
    print("This uses a word relationship API to find related words\n")
    print("Type 'quit' to exit\n")
    
    while True:
        word = input("Enter word: ").strip()
        
        if word.lower() == 'quit':
            break
        
        if not word:
            continue
        
        print(f"\nSearching for '{word}'...")
        
        # Get meaning (related words)
        meaning = translator.get_meaning(word)
        
        if meaning:
            print(f"\n{word} = {meaning}")
        else:
            print(f"\n{word} = No related words found")
        
        # Also show synonyms
        synonyms = translator.get_synonyms(word)
        if synonyms and len(synonyms) > 0:
            syn_words = [s['word'] for s in synonyms[:10]]
            print(f"Synonyms: {', '.join(syn_words)}")
        
        print()


if __name__ == "__main__":
    main()