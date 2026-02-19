"""
Word Translator - Online Only Version
Uses ONLY online APIs (no local dictionary)
"""

import requests
import json
import re
import urllib.request
import urllib.parse

class WordTranslator:
    """Class to handle word translation using ONLY online APIs."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        })
        self.cache = {}
    
    def fetch_from_dictionary_api(self, word: str) -> str:
        """Try the Free Dictionary API."""
        endpoints = [
            "https://api.dictionaryapi.dev/api/v2/entries/en/",
            "https://api.dictionaryapi.dev/api/v2/entries/en_US/",
            "https://api.dictionaryapi.dev/api/v2/entries/en-GB/"
        ]
        
        for endpoint in endpoints:
            try:
                response = self.session.get(f"{endpoint}{word}", timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    if data and len(data) > 0:
                        meanings = data[0].get('meanings', [])
                        if meanings:
                            definitions = meanings[0].get('definitions', [])
                            if definitions:
                                return definitions[0].get('definition', '')
            except Exception as e:
                continue
        
        return None
    
    def fetch_from_oxford(self, word: str) -> str:
        """Try Oxford Learners Dictionary (free, no API key needed)."""
        try:
            url = f"https://www.oxfordlearnersdictionaries.com/definition/english/{word}"
            response = self.session.get(url, timeout=15)
            if response.status_code == 200:
                # Extract definition from HTML
                html = response.text
                # Look for the definition in the HTML
                match = re.search(r'<span class="def">(.*?)</span>', html, re.DOTALL)
                if match:
                    definition = match.group(1)
                    # Clean up HTML tags
                    definition = re.sub(r'<[^>]+>', '', definition)
                    return definition.strip()
        except Exception as e:
            print(f"Oxford error: {e}")
        return None
    
    def fetch_from_cambridge(self, word: str) -> str:
        """Try Cambridge Dictionary."""
        try:
            url = f"https://dictionary.cambridge.org/dictionary/english/{word}"
            response = self.session.get(url, timeout=15)
            if response.status_code == 200:
                html = response.text
                # Look for definition
                match = re.search(r'<div class="def">(.*?)</div>', html, re.DOTALL)
                if match:
                    definition = match.group(1)
                    definition = re.sub(r'<[^>]+>', '', definition)
                    return definition.strip()
        except Exception as e:
            print(f"Cambridge error: {e}")
        return None
    
    def fetch_from_macmillan(self, word: str) -> str:
        """Try Macmillan Dictionary."""
        try:
            url = f"https://www.macmillandictionary.com/dictionary/english/{word}"
            response = self.session.get(url, timeout=15)
            if response.status_code == 200:
                html = response.text
                match = re.search(r'<span class="definition">(.*?)</span>', html, re.DOTALL)
                if match:
                    definition = match.group(1)
                    definition = re.sub(r'<[^>]+>', '', definition)
                    return definition.strip()
        except Exception as e:
            print(f"Macmillan error: {e}")
        return None
    
    def fetch_from_longman(self, word: str) -> str:
        """Try Longman Dictionary."""
        try:
            url = f"https://www.ldoceonline.com/dictionary/english/{word}"
            response = self.session.get(url, timeout=15)
            if response.status_code == 200:
                html = response.text
                match = re.search(r'<span class="DEF">(.*?)</span>', html, re.DOTALL)
                if match:
                    definition = match.group(1)
                    definition = re.sub(r'<[^>]+>', '', definition)
                    return definition.strip()
        except Exception as e:
            print(f"Longman error: {e}")
        return None
    
    def get_simple_meaning(self, word: str) -> str:
        """Get simple meaning for a word using online sources."""
        if word.lower() in self.cache:
            return self.cache[word.lower()]
        
        print(f"Searching for '{word}'...")
        
        # Try Dictionary API first
        result = self.fetch_from_dictionary_api(word)
        if result:
            self.cache[word.lower()] = result
            return result
        
        # Try Oxford Dictionary
        result = self.fetch_from_oxford(word)
        if result:
            self.cache[word.lower()] = result
            return result
        
        # Try Cambridge Dictionary
        result = self.fetch_from_cambridge(word)
        if result:
            self.cache[word.lower()] = result
            return result
        
        # Try Macmillan Dictionary
        result = self.fetch_from_macmillan(word)
        if result:
            self.cache[word.lower()] = result
            return result
        
        # Try Longman Dictionary
        result = self.fetch_from_longman(word)
        if result:
            self.cache[word.lower()] = result
            return result
        
        return "No definition found online. Please check your internet connection."


def main():
    """Main function."""
    translator = WordTranslator()
    
    print("=== Word Translator (Online Only) ===")
    print("Tries multiple online dictionaries to find definitions")
    print("Type 'quit' to exit\n")
    
    while True:
        word = input("Enter word: ").strip()
        
        if word.lower() == 'quit':
            break
        
        if not word:
            continue
        
        meaning = translator.get_simple_meaning(word)
        
        print(f"\n{word} = {meaning}\n")


if __name__ == "__main__":
    main()