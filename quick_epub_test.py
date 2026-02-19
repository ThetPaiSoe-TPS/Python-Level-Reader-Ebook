#!/usr/bin/env python3
"""Quick test script to verify Chapter7ToEnd.epub has iOS compatibility fixes"""

import zipfile
import tempfile
import os

def test_ios_fixes():
    """Test if all iOS compatibility fixes are present in the EPUB file"""
    
    epub_path = "Chapter7ToEnd.epub"
    print(f"Testing {epub_path} for iOS compatibility fixes...")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        with zipfile.ZipFile(epub_path, 'r') as epub_zip:
            epub_zip.extractall(temp_dir)
            
        oebps_dir = os.path.join(temp_dir, 'OEBPS')
        page_files = [f for f in os.listdir(oebps_dir) if f.startswith('page_') and f.endswith('.xhtml')]
        
        print(f"Found {len(page_files)} page files")
        
        all_pages_pass = True
        
        for page_file in page_files:
            page_path = os.path.join(oebps_dir, page_file)
            
            with open(page_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            errors = []
            
            if '-webkit-text-fill-color' not in content:
                errors.append("Missing -webkit-text-fill-color property")
                
            if "-apple-system, BlinkMacSystemFont" not in content:
                errors.append("Missing iOS-friendly font stack")
                
            if '!important' not in content:
                errors.append("Missing !important styles")
                
            if errors:
                all_pages_pass = False
                print(f"\nPage {page_file} failed:")
                for error in errors:
                    print(f"  - {error}")
            else:
                print(f"\nPage {page_file} passed all tests")
                
        return all_pages_pass

if __name__ == "__main__":
    try:
        if test_ios_fixes():
            print("\nAll iOS compatibility fixes verified successfully!")
        else:
            print("\nSome iOS compatibility fixes are missing!")
            exit(1)
    except Exception as e:
        print(f"\nError: {e}")
        exit(1)
