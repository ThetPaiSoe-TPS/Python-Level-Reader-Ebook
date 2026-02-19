import zipfile
import tempfile
import os
import re

def inspect_epub(epub_path):
    """Inspect EPUB file for iOS compatibility fixes."""
    
    if not os.path.exists(epub_path):
        print(f"Error: File not found - {epub_path}")
        return False
    
    with tempfile.TemporaryDirectory() as temp_dir:
        try:
            with zipfile.ZipFile(epub_path, 'r') as epub_zip:
                epub_zip.extractall(temp_dir)
            
            # Check if it's an EPUB file
            if not os.path.exists(os.path.join(temp_dir, 'mimetype')) or \
               not os.path.exists(os.path.join(temp_dir, 'META-INF')) or \
               not os.path.exists(os.path.join(temp_dir, 'OEBPS')):
                print("Error: Not a valid EPUB file")
                return False
            
            print("=== EPUB File Inspection ===")
            print(f"File: {epub_path}")
            print(f"Size: {os.path.getsize(epub_path)} bytes")
            print()
            
            # Check pages in OEBPS directory
            oebps_dir = os.path.join(temp_dir, 'OEBPS')
            page_files = [f for f in os.listdir(oebps_dir) if f.startswith('page_') and f.endswith('.xhtml')]
            
            if not page_files:
                print("Error: No page files found in OEBPS directory")
                return False
            
            print(f"Found {len(page_files)} page files")
            print()
            
            # Check iOS compatibility features
            ios_fixes = {
                'webkit_text_fill_color': False,
                'ios_font_stack': False,
                'important_styles': False,
                'proper_html_structure': False
            }
            
            # Inspect first page file
            first_page = os.path.join(oebps_dir, page_files[0])
            with open(first_page, 'r', encoding='utf-8') as f:
                page_content = f.read()
            
            print("=== First Page Inspection ===")
            print(f"File: {page_files[0]}")
            
            # Check for -webkit-text-fill-color property
            if '-webkit-text-fill-color' in page_content:
                ios_fixes['webkit_text_fill_color'] = True
                print("OK -webkit-text-fill-color property found")
            
            # Check for iOS-friendly font stack
            ios_font_stack = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif"
            if ios_font_stack in page_content:
                ios_fixes['ios_font_stack'] = True
                print("OK iOS-friendly font stack found")
            
            # Check for !important styles
            if '!important' in page_content:
                ios_fixes['important_styles'] = True
                print("OK !important styles found")
            
            # Check for proper HTML structure
            if '<!DOCTYPE html' in page_content and 'xmlns="http://www.w3.org/1999/xhtml"' in page_content:
                ios_fixes['proper_html_structure'] = True
                print("OK Proper XHTML structure found")
            
            print()
            
            # Check all pages for any missing fixes
            print("=== Checking All Pages for Consistency ===")
            all_pages_good = True
            
            for page_file in page_files:
                page_path = os.path.join(oebps_dir, page_file)
                with open(page_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                page_ok = True
                
                if not '-webkit-text-fill-color' in content:
                    page_ok = False
                    print(f"ERROR Page {page_file}: Missing -webkit-text-fill-color")
                
                if not ios_font_stack in content:
                    page_ok = False
                    print(f"ERROR Page {page_file}: Missing iOS font stack")
                
                if not page_ok:
                    all_pages_good = False
            
            print()
            
            # Summary
            print("=== iOS Compatibility Fixes Summary ===")
            print(f"-webkit-text-fill-color: {ios_fixes['webkit_text_fill_color']}")
            print(f"iOS font stack: {ios_fixes['ios_font_stack']}")
            print(f"!important styles: {ios_fixes['important_styles']}")
            print(f"Proper HTML structure: {ios_fixes['proper_html_structure']}")
            print(f"All pages consistent: {all_pages_good}")
            
            print()
            
            # Overall status
            if all(ios_fixes.values()) and all_pages_good:
                print("SUCCESS All iOS compatibility fixes are correctly applied!")
                return True
            else:
                print("FAILURE Some iOS compatibility fixes are missing or inconsistent!")
                return False
                
        except Exception as e:
            print(f"Error: {e}")
            return False

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python inspect_epub_for_ios_fixes.py <epub_file1> [epub_file2] ...")
        sys.exit(1)
    
    for epub_file in sys.argv[1:]:
        print(f"Checking {epub_file} for iOS compatibility fixes...")
        print()
        
        if inspect_epub(epub_file):
            print(f"\nSUCCESS {epub_file} contains all iOS compatibility fixes!")
        else:
            print(f"\nFAILURE {epub_file} is missing iOS compatibility fixes!")
        print("=" * 50)
        print()
