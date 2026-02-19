"""
Level-3 Vocabulary Finder
Finds intermediate to advanced vocabulary (Level-3+) from a text file
and displays their online definitions.

Level-3+ = B1/B2 intermediate to advanced words (excludes basic words like "cat", "eat")
Uses word frequency to determine level - words beyond top 3000 are considered Level-3+

Output format:
- Original text with Level-3+ words in **bold**
- Definitions added after each sentence
"""

import urllib.request
import urllib.parse
import urllib.error
import json
import re
import ssl
import sys
from collections import Counter


class Level3VocabularyFinder:
    """Find Level-3+ vocabulary and fetch online definitions."""
    
    def __init__(self):
        self.datamuse_url = "https://api.datamuse.com/"
        self.dictionary_url = "https://api.dictionaryapi.dev/api/v2/entries/en/"
        self.frequency_cache = {}
        self.definition_cache = {}
        # Words in top 3000 are considered Level 1-2 (basic)
        # Frequency score threshold: words with score < 10 are considered Level-3+
        self.frequency_threshold = 10
        
    def create_ssl_context(self):
        """Create SSL context for HTTPS requests."""
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        return ctx
    
    def fetch_url(self, url):
        """Fetch data from URL with multiple fallback methods."""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        # Method 1: With SSL context
        try:
            ctx = self.create_ssl_context()
            req = urllib.request.Request(url, headers=headers)
            response = urllib.request.urlopen(req, timeout=15, context=ctx)
            return json.loads(response.read())
        except Exception as e:
            pass
        
        # Method 2: Without SSL context
        try:
            req = urllib.request.Request(url, headers=headers)
            response = urllib.request.urlopen(req, timeout=15)
            return json.loads(response.read())
        except Exception as e:
            pass
        
        # Method 3: With proxy handler
        try:
            proxy_handler = urllib.request.ProxyHandler({})
            opener = urllib.request.build_opener(proxy_handler)
            req = urllib.request.Request(url, headers=headers)
            response = opener.open(req, timeout=15)
            return json.loads(response.read())
        except Exception as e:
            pass
        
        return None
    
    def get_word_frequency(self, word):
        """
        Get word frequency score from Datamuse API.
        Higher score = more common word (Level 1-2)
        Lower score = less common word (Level-3+)
        """
        word = word.lower()
        if word in self.frequency_cache:
            return self.frequency_cache[word]
        
        # Use Datamuse API to get frequency information
        url = f"{self.datamuse_url}words?sp={urllib.parse.quote(word)}&md=f"
        
        data = self.fetch_url(url)
        
        if data and len(data) > 0:
            # Get frequency score from tags
            tags = data[0].get('tags', [])
            for tag in tags:
                if tag.startswith('f:'):
                    try:
                        frequency = float(tag[2:])
                        self.frequency_cache[word] = frequency
                        return frequency
                    except ValueError:
                        pass
            
            # If no frequency tag, check if word exists in results
            # Words that exist but have no frequency are likely uncommon
            self.frequency_cache[word] = 0
            return 0
        
        # Word not found - might be rare or misspelled
        self.frequency_cache[word] = -1
        return -1
    
    def is_level3_plus(self, word):
        """
        Determine if a word is Level-3+ (intermediate to advanced).
        Returns True if word is Level-3 or higher.
        """
        frequency = self.get_word_frequency(word)
        
        # Word not found in dictionary - might be proper noun or rare
        if frequency == -1:
            return False
        
        # Low frequency = Level-3+ (less common, more advanced)
        # High frequency = Level 1-2 (common, basic)
        # Threshold: frequency < 10 indicates Level-3+
        return frequency < self.frequency_threshold and frequency >= 0
    
    def get_definition(self, word):
        """Fetch definition from Free Dictionary API."""
        word = word.lower()
        if word in self.definition_cache:
            return self.definition_cache[word]
        
        url = f"{self.dictionary_url}{word}"
        data = self.fetch_url(url)
        
        if data and len(data) > 0:
            try:
                meanings = data[0].get('meanings', [])
                if meanings:
                    definitions = []
                    for meaning in meanings[:2]:  # Get up to 2 meanings
                        part_of_speech = meaning.get('partOfSpeech', '')
                        defs = meaning.get('definitions', [])
                        if defs:
                            definition = defs[0].get('definition', '')
                            if definition:
                                definitions.append(f"({part_of_speech}) {definition}")
                    
                    if definitions:
                        result = "; ".join(definitions)
                        self.definition_cache[word] = result
                        return result
            except Exception as e:
                pass
        
        self.definition_cache[word] = None
        return None
    
    def extract_words(self, text):
        """Extract unique words from text."""
        # Remove punctuation and split into words
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        # Filter out very short words (likely not vocabulary)
        words = [w for w in words if len(w) > 2]
        # Get unique words
        unique_words = list(set(words))
        return unique_words
    
    def split_into_sentences(self, text):
        """Split text into sentences while preserving original formatting."""
        # Split by sentence-ending punctuation followed by space or end of text
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s for s in sentences if s.strip()]
    
    def find_level3_words_in_sentence(self, sentence, level3_words_set):
        """Find all Level-3+ words in a sentence (case-insensitive match)."""
        found_words = []
        words = re.findall(r'\b[a-zA-Z]+\b', sentence)
        
        for word in words:
            if len(word) > 2 and word.lower() in level3_words_set:
                found_words.append(word)
        
        return found_words
    
    def bold_words_in_text(self, text, level3_words_set):
        """Bold all Level-3+ words in text using **word** format."""
        def replace_word(match):
            word = match.group(0)
            if len(word) > 2 and word.lower() in level3_words_set:
                return f"**{word}**"
            return word
        
        # Match word boundaries and replace Level-3+ words
        return re.sub(r'\b[a-zA-Z]+\b', replace_word, text)
    
    def process_file(self, file_path):
        """
        Process a text file and find Level-3+ vocabulary.
        Returns the processed text with bolded words and definitions.
        """
        print(f"\nReading file: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
        except FileNotFoundError:
            print(f"Error: File '{file_path}' not found.")
            return None, []
        except Exception as e:
            print(f"Error reading file: {e}")
            return None, []
        
        # Extract words
        words = self.extract_words(text)
        print(f"Found {len(words)} unique words in the text.\n")
        
        # Find Level-3+ words
        level3_words = []
        print("Analyzing word levels...")
        print("-" * 50)
        
        for i, word in enumerate(sorted(words)):
            print(f"Checking: {word}...", end=" ")
            
            if self.is_level3_plus(word):
                freq = self.frequency_cache.get(word, 0)
                print(f"Level-3+ (frequency: {freq:.2f})")
                level3_words.append(word)
            else:
                freq = self.frequency_cache.get(word, -1)
                if freq == -1:
                    print("skipped (not found)")
                else:
                    print(f"Level 1-2 (frequency: {freq:.2f})")
        
        print("-" * 50)
        print(f"\nFound {len(level3_words)} Level-3+ vocabulary words.\n")
        
        # Get definitions for all Level-3+ words
        print("Fetching online definitions...")
        print("=" * 50)
        
        word_definitions = {}
        for word in sorted(level3_words):
            definition = self.get_definition(word)
            word_definitions[word.lower()] = definition
            if definition:
                print(f"\n{word.upper()}")
                print(f"  Definition: {definition}")
            else:
                print(f"\n{word.upper()}")
                print(f"  Definition: Not available from online dictionary")
        
        print("\n" + "=" * 50)
        
        # Create set of Level-3+ words for fast lookup
        level3_words_set = set(w.lower() for w in level3_words)
        
        # Process text: split into sentences, bold words, add definitions
        sentences = self.split_into_sentences(text)
        processed_lines = []
        
        for sentence in sentences:
            # Bold Level-3+ words in the sentence
            bolded_sentence = self.bold_words_in_text(sentence, level3_words_set)
            processed_lines.append(bolded_sentence)
            
            # Find Level-3+ words in this sentence and add definitions
            words_in_sentence = self.find_level3_words_in_sentence(sentence, level3_words_set)
            
            if words_in_sentence:
                # Add definitions for each unique Level-3+ word in this sentence
                seen_words = set()
                for word in words_in_sentence:
                    word_lower = word.lower()
                    if word_lower not in seen_words:
                        seen_words.add(word_lower)
                        definition = word_definitions.get(word_lower, "Definition not available")
                        if definition:
                            processed_lines.append(f"    **{word}**: {definition}")
        
        return "\n".join(processed_lines), level3_words


def main():
    """Main function to run the vocabulary finder."""
    print("=" * 60)
    print("  Level-3 Vocabulary Finder")
    print("  Finds intermediate to advanced words (B1/B2+)")
    print("  Uses online dictionary APIs for definitions")
    print("=" * 60)
    
    finder = Level3VocabularyFinder()
    
    # Check if file path provided as command line argument
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
        print(f"\nProcessing file from command line: {file_path}")
        processed_text, level3_words = finder.process_file(file_path)
        
        if processed_text:
            print(f"\n\nSUMMARY: {len(level3_words)} Level-3+ words found")
            print("=" * 60)
            
            # Save processed text with bolded words and definitions
            output_file = file_path.rsplit('.', 1)[0] + '_level3_annotated.txt'
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write("Level-3+ Vocabulary Annotated Text")
                f.write("\n" + "=" * 50 + "\n")
                f.write("Level-3+ words are shown in **bold**\n")
                f.write("Definitions appear after each sentence\n")
                f.write("=" * 50 + "\n\n")
                f.write(processed_text)
            print(f"\nAnnotated text saved to: {output_file}")
            
            # Also save word list
            word_list_file = file_path.rsplit('.', 1)[0] + '_level3_wordlist.txt'
            with open(word_list_file, 'w', encoding='utf-8') as f:
                f.write("Level-3+ Vocabulary Word List\n")
                f.write("=" * 50 + "\n\n")
                for word in sorted(level3_words):
                    definition = finder.definition_cache.get(word.lower(), "Definition not available")
                    f.write(f"{word.upper()}\n")
                    f.write(f"  Definition: {definition if definition else 'Not available'}\n\n")
            print(f"Word list saved to: {word_list_file}")
        return
    
    # Interactive mode
    while True:
        print("\nEnter the path to a .txt file (or 'quit' to exit):")
        try:
            file_path = input("> ").strip()
        except EOFError:
            break
        
        if file_path.lower() == 'quit':
            print("Goodbye!")
            break
        
        if not file_path:
            print("Please enter a file path.")
            continue
        
        # Remove quotes if present
        file_path = file_path.strip('"\'')
        
        # Process the file
        processed_text, level3_words = finder.process_file(file_path)
        
        if processed_text:
            print(f"\n\nSUMMARY: {len(level3_words)} Level-3+ words found")
            print("=" * 60)
            
            # Option to save results
            try:
                save = input("\nSave results to file? (y/n): ").strip().lower()
            except EOFError:
                save = 'y'  # Default to save in non-interactive mode
            
            if save == 'y':
                output_file = file_path.rsplit('.', 1)[0] + '_level3_annotated.txt'
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write("Level-3+ Vocabulary Annotated Text")
                    f.write("\n" + "=" * 50 + "\n")
                    f.write("Level-3+ words are shown in **bold**\n")
                    f.write("Definitions appear after each sentence\n")
                    f.write("=" * 50 + "\n\n")
                    f.write(processed_text)
                print(f"\nAnnotated text saved to: {output_file}")


if __name__ == "__main__":
    main()
