import zipfile
import tempfile
import os
import shutil

def extract_epub(epub_path, extract_dir):
    if os.path.exists(extract_dir):
        shutil.rmtree(extract_dir)
    os.makedirs(extract_dir)
    
    with zipfile.ZipFile(epub_path, 'r') as epub:
        epub.extractall(extract_dir)
    return extract_dir

def compare_files(file1, file2):
    if not os.path.exists(file1) or not os.path.exists(file2):
        return None
    
    with open(file1, 'r', encoding='utf-8', errors='ignore') as f1, open(file2, 'r', encoding='utf-8', errors='ignore') as f2:
        content1 = f1.read()
        content2 = f2.read()
    
    if content1 == content2:
        return "Identical"
    else:
        clean1 = ' '.join(content1.strip().split())
        clean2 = ' '.join(content2.strip().split())
        if clean1 == clean2:
            return "Similar (different whitespace)"
        else:
            return "Different content"

def main():
    epub1 = "Chapter&toEnd_fixed.epub"
    epub2 = "SampleCHAPTER61.epub"
    
    temp_dir1 = tempfile.mkdtemp()
    temp_dir2 = tempfile.mkdtemp()
    
    try:
        print("=== Extracting EPUB files ===")
        extract_epub(epub1, temp_dir1)
        extract_epub(epub2, temp_dir2)
        
        print(f"1. {epub1} extracted to: {temp_dir1}")
        print(f"2. {epub2} extracted to: {temp_dir2}")
        print()
        
        print("=== File Structure Comparison ===")
        epub1_files = []
        for root, dirs, files in os.walk(temp_dir1):
            for file in files:
                epub1_files.append(os.path.relpath(os.path.join(root, file), temp_dir1))
        
        epub2_files = []
        for root, dirs, files in os.walk(temp_dir2):
            for file in files:
                epub2_files.append(os.path.relpath(os.path.join(root, file), temp_dir2))
        
        unique_to_epub1 = set(epub1_files) - set(epub2_files)
        unique_to_epub2 = set(epub2_files) - set(epub1_files)
        
        if unique_to_epub1:
            print(f"Files unique to {epub1}:")
            for file in sorted(unique_to_epub1):
                print(f"  - {file}")
        
        if unique_to_epub2:
            print(f"Files unique to {epub2}:")
            for file in sorted(unique_to_epub2):
                print(f"  - {file}")
        
        if not unique_to_epub1 and not unique_to_epub2:
            print("Both EPUBs have identical file structure")
        
        print()
        
        common_files = set(epub1_files) & set(epub2_files)
        print("=== Common Files Content Comparison ===")
        
        for file in sorted(common_files):
            file1_path = os.path.join(temp_dir1, file)
            file2_path = os.path.join(temp_dir2, file)
            
            result = compare_files(file1_path, file2_path)
            
            if result == "Identical":
                print(f"{file}: Identical")
            elif result == "Similar (different whitespace)":
                print(f"{file}: Similar (whitespace differences)")
            elif result == "Different content":
                print(f"{file}: Different")
            else:
                print(f"{file}: Not found in one or both EPUBs")
        
        print()
        
        print("=== Detailed Key Files Comparison ===")
        
        opf1 = os.path.join(temp_dir1, 'OEBPS', 'content.opf')
        opf2 = os.path.join(temp_dir2, 'OEBPS', 'content.opf')
        if os.path.exists(opf1) and os.path.exists(opf2):
            print("\n--- content.opf ---")
            with open(opf1, 'r', encoding='utf-8', errors='ignore') as f1, open(opf2, 'r', encoding='utf-8', errors='ignore') as f2:
                print(f"{epub1}: {len(f1.read())} bytes")
                print(f"{epub2}: {len(f2.read())} bytes")
        
        css1 = os.path.join(temp_dir1, 'OEBPS', 'styles.css')
        css2 = os.path.join(temp_dir2, 'OEBPS', 'styles.css')
        if os.path.exists(css1) and os.path.exists(css2):
            print("\n--- styles.css ---")
            with open(css1, 'r', encoding='utf-8', errors='ignore') as f1, open(css2, 'r', encoding='utf-8', errors='ignore') as f2:
                print(f"{epub1}: {len(f1.read())} bytes")
                print(f"{epub2}: {len(f2.read())} bytes")
        
        print("\n--- Page Files ---")
        oebps1 = os.path.join(temp_dir1, 'OEBPS')
        oebps2 = os.path.join(temp_dir2, 'OEBPS')
        
        if os.path.exists(oebps1) and os.path.exists(oebps2):
            epub1_pages = sorted([f for f in os.listdir(oebps1) if f.startswith('page_') and (f.endswith('.html') or f.endswith('.xhtml'))])
            epub2_pages = sorted([f for f in os.listdir(oebps2) if f.startswith('page_') and (f.endswith('.html') or f.endswith('.xhtml'))])
            
            print(f"{epub1}: {len(epub1_pages)} pages")
            print(f"{epub2}: {len(epub2_pages)} pages")
            
            if epub1_pages and epub2_pages:
                first_page1 = os.path.join(oebps1, epub1_pages[0])
                first_page2 = os.path.join(oebps2, epub2_pages[0])
                
                print(f"\nFirst page:")
                with open(first_page1, 'r', encoding='utf-8', errors='ignore') as f1, open(first_page2, 'r', encoding='utf-8', errors='ignore') as f2:
                    print(f"{epub1}: {len(f1.read())} bytes")
                    print(f"{epub2}: {len(f2.read())} bytes")
        
        print("\n=== iOS Compatibility Features ===")
        
        for epub_file, temp_dir in [(epub1, temp_dir1), (epub2, temp_dir2)]:
            print(f"\nChecking {epub_file}:")
            
            oebps_dir = os.path.join(temp_dir, 'OEBPS')
            if not os.path.exists(oebps_dir):
                print("  OEBPS directory not found")
                continue
            
            page_files = sorted([f for f in os.listdir(oebps_dir) if f.startswith('page_') and (f.endswith('.html') or f.endswith('.xhtml'))])
            
            if page_files:
                first_page_path = os.path.join(oebps_dir, page_files[0])
                with open(first_page_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                has_webkit_text_fill = '-webkit-text-fill-color' in content
                has_ios_font_stack = "-apple-system, BlinkMacSystemFont" in content
                has_important = '!important' in content
                
                print(f"  -webkit-text-fill-color: {has_webkit_text_fill}")
                print(f"  iOS font stack: {has_ios_font_stack}")
                print(f"  !important styles: {has_important}")
        
        print()
        
        print("=== Extracting content.opf and styles.css for manual comparison ===")
        if os.path.exists(opf1) and os.path.exists(opf2):
            shutil.copy(opf1, "content1.opf")
            shutil.copy(opf2, "content2.opf")
            
        if os.path.exists(css1) and os.path.exists(css2):
            shutil.copy(css1, "styles1.css")
            shutil.copy(css2, "styles2.css")
            
        if os.path.exists(os.path.join(oebps1, epub1_pages[0])) and os.path.exists(os.path.join(oebps2, epub2_pages[0])):
            shutil.copy(os.path.join(oebps1, epub1_pages[0]), "page1.html")
            shutil.copy(os.path.join(oebps2, epub2_pages[0]), "page2.html")
        
        print("Key files extracted for manual comparison")
        
    finally:
        shutil.rmtree(temp_dir1)
        shutil.rmtree(temp_dir2)
        print("Temporary directories cleaned up")

if __name__ == "__main__":
    main()