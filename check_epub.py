import zipfile
import os
import shutil

def check_epub(epub_path, extract_dir):
    # Clear existing extract directory
    if os.path.exists(extract_dir):
        shutil.rmtree(extract_dir)
    os.makedirs(extract_dir)
    
    # Open and extract EPUB file
    with zipfile.ZipFile(epub_path, 'r') as epub:
        epub.extractall(extract_dir)
    
    print(f"EPUB file '{epub_path}' extracted to '{extract_dir}'")
    print("\n=== File Structure ===")
    for root, dirs, files in os.walk(extract_dir):
        level = root.replace(extract_dir, '').count(os.sep)
        indent = ' ' * 2 * level
        print(f'{indent}{os.path.basename(root)}/')
        for file in files:
            print(f'{indent}  {file}')
    
    print("\n=== META-INF/container.xml ===")
    container_path = os.path.join(extract_dir, 'META-INF', 'container.xml')
    if os.path.exists(container_path):
        with open(container_path, 'r', encoding='utf-8') as f:
            print(f.read())
    
    print("\n=== mimetype ===")
    mimetype_path = os.path.join(extract_dir, 'mimetype')
    if os.path.exists(mimetype_path):
        with open(mimetype_path, 'r', encoding='utf-8') as f:
            print(f.read())
    
    print("\n=== OEBPS/ ===")
    oebps_dir = os.path.join(extract_dir, 'OEBPS')
    if os.path.exists(oebps_dir):
        print("Files in OEBPS:")
        for filename in os.listdir(oebps_dir):
            print(f"  {filename}")
            
        # Check content.opf
        opf_path = os.path.join(oebps_dir, 'content.opf')
        if os.path.exists(opf_path):
            print("\n--- content.opf ---")
            with open(opf_path, 'r', encoding='utf-8') as f:
                print(f.read())
            
        # Check toc.ncx
        ncx_path = os.path.join(oebps_dir, 'toc.ncx')
        if os.path.exists(ncx_path):
            print("\n--- toc.ncx ---")
            with open(ncx_path, 'r', encoding='utf-8') as f:
                print(f.read())
            
        # Check CSS and HTML files
        css_path = os.path.join(oebps_dir, 'styles.css')
        if os.path.exists(css_path):
            print("\n--- styles.css ---")
            with open(css_path, 'r', encoding='utf-8') as f:
                print(f.read())
                
        html_files = [f for f in os.listdir(oebps_dir) if f.endswith('.html')]
        for html_file in html_files:
            print(f"\n--- {html_file} ---")
            with open(os.path.join(oebps_dir, html_file), 'r', encoding='utf-8') as f:
                print(f.read()[:500] + "..." if len(f.read()) > 500 else f.read())

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        epub_file = sys.argv[1]
    else:
        epub_file = "Chapter7ToEnd.epub"
        
    extract_dir = "epub_contents"
    check_epub(epub_file, extract_dir)
