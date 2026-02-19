"""
Script to fix iOS compatibility issues in EPUB files.
This script addresses common issues that prevent EPUBs from opening on iOS devices.
"""

import zipfile
import tempfile
import os
import re
import shutil
from datetime import datetime

def fix_ios_epub(input_epub, output_epub):
    """
    Fix iOS compatibility issues in an EPUB file:
    1. Ensure mimetype is first and uncompressed
    2. Add iOS-compatible CSS with -webkit-text-fill-color
    3. Add proper font stack for iOS
    4. Ensure proper XHTML structure
    5. Fix any encoding issues
    """
    
    temp_dir = tempfile.mkdtemp()
    
    try:
        # Extract EPUB
        with zipfile.ZipFile(input_epub, 'r') as epub:
            epub.extractall(temp_dir)
            
        # Process all XHTML files
        oebps_dir = os.path.join(temp_dir, 'OEBPS')
        if not os.path.exists(oebps_dir):
            # Try to find the content directory
            for root, dirs, files in os.walk(temp_dir):
                for d in dirs:
                    if os.path.exists(os.path.join(root, d, 'content.opf')):
                        oebps_dir = os.path.join(root, d)
                        break
        
        # Find all page files
        page_files = []
        for f in os.listdir(oebps_dir):
            if f.endswith('.xhtml') or f.endswith('.html'):
                page_files.append(os.path.join(oebps_dir, f))
        
        print(f"Found {len(page_files)} XHTML files to process")
        
        for page_path in page_files:
            with open(page_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # iOS-compatible CSS styles
            ios_styles = '''<style>
        body { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif !important;
            font-size: 1em !important; 
            line-height: 1.6 !important; 
            margin: 1em !important;
            color: #000000 !important;
            -webkit-text-fill-color: #000000 !important;
            background-color: #FFFFFF !important;
        }
        h2 { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif !important;
            font-size: 1.5em !important; 
            font-weight: bold !important; 
            margin-top: 1em !important; 
            margin-bottom: 0.5em !important;
            color: #000000 !important;
            -webkit-text-fill-color: #000000 !important;
        }
        h3 { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif !important;
            font-size: 1.3em !important; 
            font-weight: bold !important; 
            margin-top: 0.8em !important; 
            margin-bottom: 0.4em !important;
            color: #000000 !important;
            -webkit-text-fill-color: #000000 !important;
        }
        h4 { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif !important;
            font-size: 1.1em !important; 
            font-weight: bold !important; 
            margin-top: 0.6em !important; 
            margin-bottom: 0.3em !important;
            color: #000000 !important;
            -webkit-text-fill-color: #000000 !important;
        }
        p { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif !important;
            margin-bottom: 1em !important; 
            text-align: justify !important;
            color: #000000 !important;
            -webkit-text-fill-color: #000000 !important;
        }
        ul, ol { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif !important;
            margin-bottom: 1em !important; 
            padding-left: 2em !important;
            color: #000000 !important;
            -webkit-text-fill-color: #000000 !important;
        }
        li { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif !important;
            margin: 0.3em 0 !important;
            color: #000000 !important;
            -webkit-text-fill-color: #000000 !important;
        }
    </style>'''
            
            # Replace existing style block with iOS-compatible styles
            content = re.sub(
                r'<style>.*?</style>',
                ios_styles,
                content,
                flags=re.DOTALL
            )
            
            # Ensure proper XML declaration
            if not content.startswith('<?xml'):
                content = '<?xml version="1.0" encoding="UTF-8"?>\n' + content
            
            # Ensure proper DOCTYPE
            if '<!DOCTYPE html>' not in content and '<!DOCTYPE' not in content:
                content = content.replace(
                    '<?xml version="1.0" encoding="UTF-8"?>',
                    '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE html>'
                )
            
            # Ensure html tag has proper xmlns
            if 'xmlns="http://www.w3.org/1999/xhtml"' not in content:
                content = re.sub(
                    r'<html[^>]*>',
                    '<html xmlns="http://www.w3.org/1999/xhtml">',
                    content
                )
            
            # Save fixed content
            with open(page_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"Fixed: {os.path.basename(page_path)}")
        
        # Update content.opf with proper modified date
        opf_path = os.path.join(oebps_dir, 'content.opf')
        if os.path.exists(opf_path):
            with open(opf_path, 'r', encoding='utf-8') as f:
                opf_content = f.read()
            
            # Update modified date
            current_time = datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
            opf_content = re.sub(
                r'<meta property="dcterms:modified">[^<]+</meta>',
                f'<meta property="dcterms:modified">{current_time}</meta>',
                opf_content
            )
            
            with open(opf_path, 'w', encoding='utf-8') as f:
                f.write(opf_content)
            print("Updated content.opf with new modified date")
        
        # Create the fixed EPUB with proper structure
        with zipfile.ZipFile(output_epub, 'w', zipfile.ZIP_DEFLATED) as epub:
            # CRITICAL: mimetype must be first and uncompressed
            mimetype_path = os.path.join(temp_dir, 'mimetype')
            if os.path.exists(mimetype_path):
                epub.write(mimetype_path, 'mimetype', compress_type=zipfile.ZIP_STORED)
                print("Added mimetype (uncompressed, first)")
            
            # Add META-INF directory
            meta_inf_dir = os.path.join(temp_dir, 'META-INF')
            if os.path.exists(meta_inf_dir):
                for file in os.listdir(meta_inf_dir):
                    file_path = os.path.join(meta_inf_dir, file)
                    arcname = os.path.join('META-INF', file)
                    epub.write(file_path, arcname)
                    print(f"Added: META-INF/{file}")
            
            # Add OEBPS directory
            for root, dirs, files in os.walk(oebps_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.join('OEBPS', os.path.relpath(file_path, oebps_dir))
                    epub.write(file_path, arcname)
                    print(f"Added: OEBPS/{file}")
        
        print(f"\nSuccessfully created fixed EPUB: {output_epub}")
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        shutil.rmtree(temp_dir)


def verify_epub(epub_path):
    """Verify the EPUB structure is correct for iOS."""
    print(f"\nVerifying: {epub_path}")
    
    with zipfile.ZipFile(epub_path, 'r') as epub:
        files = epub.namelist()
        
        # Check mimetype is first
        if files[0] != 'mimetype':
            print("ERROR: mimetype is not the first file!")
            return False
        print("[OK] mimetype is first file")
        
        # Check mimetype is uncompressed
        mimetype_info = epub.getinfo('mimetype')
        if mimetype_info.compress_type != zipfile.ZIP_STORED:
            print("ERROR: mimetype is compressed!")
            return False
        print("[OK] mimetype is uncompressed")
        
        # Check mimetype content
        mimetype = epub.read('mimetype').decode('utf-8')
        if mimetype != 'application/epub+zip':
            print(f"ERROR: Invalid mimetype content: {mimetype}")
            return False
        print("[OK] mimetype content is correct")
        
        # Check container.xml exists
        if 'META-INF/container.xml' not in files:
            print("ERROR: META-INF/container.xml not found!")
            return False
        print("[OK] META-INF/container.xml exists")
        
        # Check content.opf exists
        if not any('content.opf' in f for f in files):
            print("ERROR: content.opf not found!")
            return False
        print("[OK] content.opf exists")
        
        # Check for iOS fixes in XHTML files
        xhtml_files = [f for f in files if f.endswith('.xhtml')]
        for xhtml in xhtml_files:
            content = epub.read(xhtml).decode('utf-8')
            
            if '-webkit-text-fill-color' not in content:
                print(f"ERROR: {xhtml} missing -webkit-text-fill-color")
                return False
            
            if '-apple-system' not in content:
                print(f"ERROR: {xhtml} missing -apple-system font")
                return False
            
            if '!important' not in content:
                print(f"ERROR: {xhtml} missing !important styles")
                return False
        
        print(f"[OK] All {len(xhtml_files)} XHTML files have iOS fixes")
        
    print("\n[OK] EPUB verification passed!")
    return True


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python fix_ios_epub.py <input_epub> <output_epub>")
        print("       python fix_ios_epub.py --verify <epub>")
        sys.exit(1)
    
    if sys.argv[1] == '--verify':
        verify_epub(sys.argv[2])
    else:
        input_epub = sys.argv[1]
        output_epub = sys.argv[2]
        
        if fix_ios_epub(input_epub, output_epub):
            verify_epub(output_epub)
