import zipfile
import re

def check_vocabulary_definitions(epub_path):
    with zipfile.ZipFile(epub_path, 'r') as zipf:
        page_files = [name for name in zipf.namelist() if name.startswith('OEBPS/page') and name.endswith('.xhtml')]
        
        for page_file in page_files:
            with zipf.open(page_file) as f:
                content = f.read().decode('utf-8')
                
            # Find all vocabulary definitions like "<span>term</span> = definition"
            definitions = re.findall(r'<span.*?>([^<]+)</span>\s*=', content)
            
            print(f"Found {len(definitions)} vocabulary definitions:")
            for term in definitions:
                print(f"  - {term}")
                
            # Check if any terms have uppercase letters
            uppercase_terms = [term for term in definitions if term[0].isupper()]
            print(f"\nTerms with uppercase first letter: {len(uppercase_terms)}")
            for term in uppercase_terms:
                print(f"  - {term}")
                
            # Check for specific example terms
            print("\nChecking specific terms:")
            specific_terms = ['Incarnated', 'incarnated', 'Empathy', 'empathy', 'Psychic', 'psychic']
            for term in specific_terms:
                count = content.count(f'>{term}<')
                if count > 0:
                    print(f"  '{term}' found {count} times")
                
            break  # Just check first page

if __name__ == "__main__":
    check_vocabulary_definitions("chapter1_6_with_lowercase_defs.epub")
