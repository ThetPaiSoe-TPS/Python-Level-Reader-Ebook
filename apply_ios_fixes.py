"""
Script to apply iOS compatibility fixes to an existing EPUB file
"""

import zipfile
import tempfile
import os
import re

def apply_ios_fixes(input_epub, output_epub):
    """
    Apply iOS compatibility fixes to an EPUB file:
    1. Add -webkit-text-fill-color property
    2. Add iOS-friendly font stack
    3. Add !important styles
    """
    
    temp_dir = tempfile.mkdtemp()
    
    try:
        # Extract EPUB
        with zipfile.ZipFile(input_epub, 'r') as epub:
            epub.extractall(temp_dir)
            
        # Process all page files
        oebps_dir = os.path.join(temp_dir, 'OEBPS')
        page_files = [f for f in os.listdir(oebps_dir) if f.startswith('page_') and f.endswith('.xhtml')]
        
        for page_file in page_files:
            page_path = os.path.join(oebps_dir, page_file)
            
            with open(page_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # Fix CSS styles
            # Replace default font family with iOS-friendly stack
            old_font = 'font-family: serif;'
            new_font = 'font-family: -apple-system, BlinkMacSystemFont, \'Segoe UI\', Roboto, Oxygen, Ubuntu, Cantarell, \'Open Sans\', \'Helvetica Neue\', sans-serif, serif !important;'
            
            # Replace body styles
            content = re.sub(
                r'<style>.*?body \{.*?\}',
                '''<style>
        body { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif, serif !important; 
            font-size: 1em; 
            line-height: 1.6; 
            margin: 1em; 
            color: #000000 !important;
            -webkit-text-fill-color: #000000 !important;
        }''',
                content,
                flags=re.DOTALL
            )
            
            # Add !important to all style properties that need it
            content = re.sub(r'font-family:', 'font-family: -apple-system, BlinkMacSystemFont, \'Segoe UI\', Roboto, Oxygen, Ubuntu, Cantarell, \'Open Sans\', \'Helvetica Neue\', sans-serif, serif !important;', content)
            content = re.sub(r'color:', 'color: #000000 !important;', content)
            content = re.sub(r'font-size:', 'font-size: 1em !important;', content)
            content = re.sub(r'line-height:', 'line-height: 1.6 !important;', content)
            content = re.sub(r'margin:', 'margin: 1em !important;', content)
            
            # Add -webkit-text-fill-color to paragraphs and lists
            content = re.sub(r'<p>', '<p style="color: #000000 !important; -webkit-text-fill-color: #000000 !important;">', content)
            content = re.sub(r'<li>', '<li style="margin: 0.3em 0; color: #000000 !important; -webkit-text-fill-color: #000000 !important;">', content)
            
            # Save fixed content
            with open(page_path, 'w', encoding='utf-8') as f:
                f.write(content)
                
        # Rezip the EPUB
        with zipfile.ZipFile(output_epub, 'w', zipfile.ZIP_DEFLATED) as epub:
            # First add mimetype uncompressed
            epub.write(os.path.join(temp_dir, 'mimetype'), 'mimetype', compress_type=zipfile.ZIP_STORED)
            
            # Add other files
            for root, dirs, files in os.walk(temp_dir):
                for file in files:
                    if file == 'mimetype':
                        continue
                        
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, temp_dir)
                    
                    epub.write(file_path, arcname)
                    
        print(f"iOS compatibility fixes applied to {output_epub}")
        return True
        
    finally:
        import shutil
        shutil.rmtree(temp_dir)
        
    return False

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) != 3:
        print("Usage: python apply_ios_fixes.py <input_epub> <output_epub>")
        sys.exit(1)
        
    input_epub = sys.argv[1]
    output_epub = sys.argv[2]
    
    apply_ios_fixes(input_epub, output_epub)
