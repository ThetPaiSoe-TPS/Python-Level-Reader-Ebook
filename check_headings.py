import zipfile
import re

def check_epub_headings(epub_path):
    with zipfile.ZipFile(epub_path, 'r') as zipf:
        page_files = [name for name in zipf.namelist() if name.startswith('OEBPS/page') and name.endswith('.xhtml')]
        
        for page_file in page_files:
            print(f"\n=== Page: {page_file} ===")
            with zipf.open(page_file) as f:
                content = f.read().decode('utf-8')
                
            # Find all heading tags
            headings = re.findall(r'<h[2-4].*?>(.*?)</h[2-4]>', content, re.DOTALL)
            
            for heading in headings:
                print(f"  Heading: {heading.strip()}")
                
            # Find heading styles
            heading_styles = re.findall(r'<h[2-4].*?style="([^"]+)"', content)
            for style in heading_styles:
                print(f"  Style: {style}")
                
            break  # Just check first page

if __name__ == "__main__":
    check_epub_headings("chapter1_6_final.epub")
