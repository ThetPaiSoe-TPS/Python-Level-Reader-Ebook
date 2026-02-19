#!/usr/bin/env python3
"""
Script to check and split EPUB pages if they're too large for iOS compatibility
"""

import os
import sys
import zipfile
import tempfile
import shutil
import re

def check_and_split_epub(input_epub, output_epub, max_page_size=30000):
    """
    Check EPUB page sizes and split if they exceed max_page_size (bytes)
    """
    temp_dir = tempfile.mkdtemp()
    
    try:
        # Extract EPUB
        with zipfile.ZipFile(input_epub, 'r') as epub:
            epub.extractall(temp_dir)
            
        # Find all page files
        oebps_dir = os.path.join(temp_dir, 'OEBPS')
        page_files = [f for f in os.listdir(oebps_dir) if f.startswith('page_') and f.endswith('.xhtml')]
        page_files.sort()
        
        new_pages = []
        
        for page_file in page_files:
            page_path = os.path.join(oebps_dir, page_file)
            
            with open(page_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            print(f"Checking {page_file}: {len(content)} bytes")
            
            # If page is too large, split it
            if len(content) > max_page_size:
                print(f"Page {page_file} is too large ({len(content)} bytes), splitting...")
                
                # Find suitable split points (around headings)
                splits = []
                # Look for h3 or h4 headings to split on
                heading_pattern = r'(<h[34]>.*?</h[34]>)'
                
                parts = re.split(heading_pattern, content)
                
                current_part = []
                current_size = 0
                
                for part in parts:
                    part_size = len(part.encode('utf-8'))
                    
                    if part.startswith('<h') and current_size > max_page_size / 2:
                        # Split before this heading
                        if current_part:
                            new_pages.append(''.join(current_part))
                            current_part = []
                            current_size = 0
                        
                    current_part.append(part)
                    current_size += part_size
                    
                    if current_size > max_page_size:
                        new_pages.append(''.join(current_part))
                        current_part = []
                        current_size = 0
                
                if current_part:
                    new_pages.append(''.join(current_part))
            else:
                new_pages.append(content)
                
        # Recreate EPUB structure with new pages
        create_new_epub(temp_dir, oebps_dir, new_pages, output_epub)
        
        print(f"Successfully created {output_epub} with {len(new_pages)} pages")
        
    finally:
        shutil.rmtree(temp_dir)

def create_new_epub(temp_dir, oebps_dir, new_pages, output_epub):
    """Recreate EPUB with new pages"""
    # Remove old page files
    for f in os.listdir(oebps_dir):
        if f.startswith('page_') and f.endswith('.xhtml'):
            os.remove(os.path.join(oebps_dir, f))
            
    # Write new page files
    for i, page_content in enumerate(new_pages):
        page_num = i + 1
        filename = f"page_{page_num:04d}.xhtml"
        file_path = os.path.join(oebps_dir, filename)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(page_content)
            
    # Update content.opf
    update_content_opf(oebps_dir, len(new_pages))
    
    # Update nav.xhtml
    update_nav_xhtml(oebps_dir, len(new_pages))
    
    # Rezip the EPUB
    zip_epub(temp_dir, output_epub)

def update_content_opf(oebps_dir, num_pages):
    """Update content.opf with new manifest and spine"""
    opf_path = os.path.join(oebps_dir, 'content.opf')
    
    with open(opf_path, 'r', encoding='utf-8') as f:
        content = f.read()
        
    # Find and replace manifest items
    manifest_pattern = r'(<manifest>)(.*?)(</manifest>)'
    spine_pattern = r'(<spine.*?>)(.*?)(</spine>)'
    
    # Create new manifest items
    manifest_items = []
    spine_items = []
    
    for i in range(1, num_pages + 1):
        filename = f"page_{i:04d}.xhtml"
        manifest_items.append(f'        <item id="page{i}" href="{filename}" media-type="application/xhtml+xml"/>')
        spine_items.append(f'        <itemref idref="page{i}"/>')
        
    new_manifest = '\n'.join(manifest_items)
    new_spine = '\n'.join(spine_items)
    
    # Replace manifest and spine
    content = re.sub(manifest_pattern, r'\1\n    <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>\n' + new_manifest + r'\3', content, flags=re.DOTALL)
    content = re.sub(spine_pattern, r'\1\n' + new_spine + r'\3', content, flags=re.DOTALL)
    
    with open(opf_path, 'w', encoding='utf-8') as f:
        f.write(content)

def update_nav_xhtml(oebps_dir, num_pages):
    """Update nav.xhtml with new TOC entries"""
    nav_path = os.path.join(oebps_dir, 'nav.xhtml')
    
    with open(nav_path, 'r', encoding='utf-8') as f:
        content = f.read()
        
    # Find and replace TOC list
    nav_pattern = r'(<ol.*?>)(.*?)(</ol>)'
    
    nav_items = []
    for i in range(1, num_pages + 1):
        filename = f"page_{i:04d}.xhtml"
        nav_items.append(f'            <li><a href="{filename}">Page {i}</a></li>')
        
    new_nav = '\n'.join(nav_items)
    
    content = re.sub(nav_pattern, r'\1\n' + new_nav + r'\3', content, flags=re.DOTALL)
    
    with open(nav_path, 'w', encoding='utf-8') as f:
        f.write(content)

def zip_epub(temp_dir, output_epub):
    """Zip the EPUB file correctly"""
    if os.path.exists(output_epub):
        os.remove(output_epub)
        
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

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python split_epub_pages.py <input_epub>")
        sys.exit(1)
        
    input_epub = sys.argv[1]
    output_epub = os.path.splitext(input_epub)[0] + "_split.epub"
    
    check_and_split_epub(input_epub, output_epub, max_page_size=25000)
