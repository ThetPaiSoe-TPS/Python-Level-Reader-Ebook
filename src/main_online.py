"""
Word Translator - Online Only Version
Uses ONLY online dictionary API (no local dictionary)
"""

import urllib.request
import urllib.error
import json
import ssl

class WordTranslatorOnline:
    """Class to handle word translation using ONLY online API."""
    
    def __init__(self):
        self.api_url = "https://api.dictionaryapi.dev/api/v2/entries/en/"
        self.cache = {}
    
    def fetch_definition(self, word: str):
        """Fetch word definition using urllib."""
        print(f"Fetching definition for '{word}' from API...")
        
        # Create SSL context that doesn't verify certificates (for blocked connections)
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        
        url = f"{self.api_url}{word}"
        
        try:
            # Try with SSL context
            req = urllib.request.Request(
                url,
                headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
            )
            response = urllib.request.urlopen(req, timeout=15, context=ctx)
            data = response.read()
            return json.loads(data)
        except Exception as e:
            print(f"Error with SSL context: {e}")
        
        # Try without SSL context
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
            print(f"Error without SSL context: {e}")
        
        # Try with proxy settings
        try:
            proxy_handler = urllib.request.ProxyHandler({})
            opener = urllib.request.build_opener(proxy_handler)
            req = urllib.request.Request(url)
            response = opener.open(req, timeout=15)
            data = response.read()
            return json.loads(data)
        except Exception as e:
            print(f"Error with proxy: {e}")
        
        return None
    
    def get_meaning(self, word: str):
        """Get simple meaning for a word."""
        if word.lower() in self.cache:
            return self.cache[word.lower()]
        
        data = self.fetch_definition(word)
        if data and len(data) > 0:
            try:
                meanings = data[0].get('meanings', [])
                if meanings:
                    definitions = meanings[0].get('definitions', [])
                    if definitions:
                        definition = definitions[0].get('definition', '')
                        self.cache[word.lower()] = definition
                        return definition
            except Exception as e:
                print(f"Error parsing response: {e}")
        
        return None


def main():
    """Main function."""
    translator = WordTranslatorOnline()
    
    print("=== Word Translator (Online Only) ===")
    print("Type 'quit' to exit\n")
    
    while True:
        word = input("Enter word: ").strip()
        
        if word.lower() == 'quit':
            break
        
        if not word:
            continue
        
        meaning = translator.get_meaning(word)
        
        if meaning:
            print(f"\n{word} = {meaning}\n")
        else:
            print(f"\n{word} = No definition found\n")


if __name__ == "__main__":
    main()