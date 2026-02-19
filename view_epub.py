import zipfile
import re
import sys

def view_epub_content(epub_path):
    with zipfile.ZipFile(epub_path, 'r') as zipf:
        # Find page files
        page_files = [name for name in zipf.namelist() if 'OEBPS/page_' in name and '.xhtml' in name]
        
        if not page_files:
            print("No page files found in EPUB")
            return
            
        # Get first page
        first_page = page_files[0]
        
        print(f"Viewing {first_page}:")
        print("=" * 60)
        
        with zipf.open(first_page) as f:
            content = f.read().decode('utf-8')
        
        print(content)
        
        # Find all span tags with color
        color_spans = re.findall(r'<span style="[^"]*color: ([^;!"]+)', content)
        if color_spans:
            print("\n=== Found Colors ===")
            for color in set(color_spans):
                print(f"  - {color.strip()}")
        else:
            print("\nNo colored text spans found")
        
        print(f"\nTotal page files: {len(page_files)}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        view_epub_content(sys.argv[1])
    else:
        print("Usage: python view_epub.py <epub_file_path>")
        print("Example: python view_epub.py test_output16.epub")
