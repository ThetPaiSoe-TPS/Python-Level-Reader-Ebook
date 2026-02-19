"""
Text to EPUB Converter for iOS Compatibility
A simplified version without colors, backgrounds, or special formatting
"""

import os
import sys
import zipfile
import tempfile
import shutil
from datetime import datetime
import re


def process_text(text):
    """Process text with **bold markers** - simply remove the markers for iOS compatibility."""
    
    def replace_bold(match):
        content = match.group(1)
        # For vocabulary definitions like "**Term** = definition", ensure term is lowercase
        # Check if this occurrence is followed by " = " which indicates a definition
        match_pos = match.start()
        if match_pos + len(match.group(0)) < len(text) and text[match_pos + len(match.group(0)):match_pos + len(match.group(0)) + 3] == " = ":
            content = content.lower()
        # Simply return the content without any styling - just plain text
        return content
    
    text = re.sub(r'\*\*(.*?)\*\*', replace_bold, text)
    
    return text


def parse_text_file(file_path):
    """Parse text file and structure into pages with headings and content."""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    lines = content.split('\n')
    pages_content = []
    current_page = []
    page_num = 1
    in_list = False
    
    for line in lines:
        line = line.strip()
        
        if not line:
            continue
            
        # Handle headings (check for #### first, then ###, then ##)
        if line.startswith('#### '):
            # Close any open list before heading
            if in_list:
                current_page.append(('end_list', ''))
                in_list = False
            current_page.append(('h4', line[5:]))
        elif line.startswith('### '):
            # Close any open list before heading
            if in_list:
                current_page.append(('end_list', ''))
                in_list = False
            current_page.append(('h3', line[4:]))
        elif line.startswith('## '):
            # Close any open list before new page
            if in_list:
                current_page.append(('end_list', ''))
                in_list = False
            # Start new page for major headings
            if current_page:
                pages_content.append((page_num, current_page))
                page_num += 1
                current_page = []
            current_page.append(('h2', line[3:]))
        elif line.startswith('- '):
            # Handle list items - ensure they're wrapped in <ul>
            if not in_list:
                current_page.append(('start_list', 'ul'))
                in_list = True
            current_page.append(('li', line[2:]))
        elif line.startswith('---'):
            # Close any open list before horizontal rule
            if in_list:
                current_page.append(('end_list', ''))
                in_list = False
            # Handle horizontal rule
            current_page.append(('hr', ''))
        else:
            # Close any open list before regular paragraph
            if in_list:
                current_page.append(('end_list', ''))
                in_list = False
            # Handle regular paragraphs
            current_page.append(('p', line))
    
    # Close any remaining open list
    if in_list:
        current_page.append(('end_list', ''))
    
    # Add last page
    if current_page:
        pages_content.append((page_num, current_page))
    
    return pages_content


def create_epub3(output_path: str, title: str, pages_content: list):
    """Create an EPUB 3 file from pages content with minimal styling for iOS compatibility."""
    temp_dir = tempfile.mkdtemp()
    
    try:
        # Create directories
        meta_inf = os.path.join(temp_dir, 'META-INF')
        os.makedirs(meta_inf)
        oebps = os.path.join(temp_dir, 'OEBPS')
        os.makedirs(oebps)
        
        # Create mimetype file (must be first and uncompressed)
        mimetype_path = os.path.join(temp_dir, 'mimetype')
        with open(mimetype_path, 'w', encoding='utf-8') as f:
            f.write('application/epub+zip')
        
        # Create container.xml
        with open(os.path.join(meta_inf, 'container.xml'), 'w', encoding='utf-8') as f:
            f.write('''<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
    <rootfiles>
        <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
    </rootfiles>
</container>''')
        
        # Build manifest and spine
        manifest_items = []
        spine_items = []
        for i, (page_num, content) in enumerate(pages_content):
            filename = f"page_{i+1:04d}.xhtml"
            manifest_items.append(f'        <item id="page{i+1}" href="{filename}" media-type="application/xhtml+xml"/>')
            spine_items.append(f'        <itemref idref="page{i+1}"/>')
        
        # Create content.opf (EPUB 3 format)
        # Escape special characters for XML
        escaped_title = title.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;').replace("'", '&apos;')
        
        opf_content = f'''<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid">
    <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
        <dc:title>{escaped_title}</dc:title>
        <dc:language>en</dc:language>
        <dc:identifier id="bookid">urn:uuid:12345678-1234-1234-1234-123456789012</dc:identifier>
        <meta property="dcterms:modified">{datetime.now().strftime('%Y-%m-%dT%H:%M:%SZ')}</meta>
    </metadata>
    <manifest>
        <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
{chr(10).join(manifest_items)}
    </manifest>
    <spine>
{chr(10).join(spine_items)}
    </spine>
</package>'''
        
        with open(os.path.join(oebps, 'content.opf'), 'w', encoding='utf-8') as f:
            f.write(opf_content)
        
        # Create nav.xhtml (required for EPUB 3)
        nav_items = []
        for i, (page_num, content) in enumerate(pages_content):
            first_text = ''
            for element in content:
                if element[0] in ['h2', 'h3', 'p']:
                    first_text = element[1].split('\n')[0][:50] if element[1] else f"Page {page_num}"
                    break
            if not first_text:
                first_text = f"Page {page_num}"
            nav_items.append(f'        <li><a href="page_{i+1:04d}.xhtml">{first_text}</a></li>')
        
        nav_xhtml = '''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">
<head>
    <title>Table of Contents</title>
    <style>
        body { margin: 1em; }
        h1 { text-align: center; }
        ol { list-style-type: none; padding-left: 0; }
        li { margin: 0.5em 0; }
        a { text-decoration: none; }
    </style>
</head>
<body>
    <nav epub:type="toc" id="toc">
        <h1>Table of Contents</h1>
        <ol>
''' + '\n'.join(nav_items) + '''
        </ol>
    </nav>
</body>
</html>'''
        
        with open(os.path.join(oebps, 'nav.xhtml'), 'w', encoding='utf-8') as f:
            f.write(nav_xhtml)
        
        # Create page files with minimal styling for iOS compatibility
        for i, (page_num, content) in enumerate(pages_content):
            page_html = ''
            
            for element_type, element_content in content:
                # Only process ** markers for non-heading elements
                if element_type in ['h2', 'h3', 'h4']:
                    # Don't apply ** processing to headings, just remove the markers
                    clean_content = element_content.replace('**', '')
                    if element_type == 'h2':
                        page_html += f'<h2>{clean_content}</h2>\n'
                    elif element_type == 'h3':
                        page_html += f'<h3>{clean_content}</h3>\n'
                    elif element_type == 'h4':
                        page_html += f'<h4>{clean_content}</h4>\n'
                elif element_type == 'start_list':
                    # Start a list container
                    page_html += f'<{element_content}>\n'
                elif element_type == 'end_list':
                    # End the list container
                    # Find the last opened list tag to close
                    if '<ul>' in page_html and '</ul>' not in page_html.split('<ul>')[-1]:
                        page_html += '</ul>\n'
                    elif '<ol>' in page_html and '</ol>' not in page_html.split('<ol>')[-1]:
                        page_html += '</ol>\n'
                else:
                    processed_content = process_text(element_content)
                    
                    if element_type == 'li':
                        page_html += f'<li>{processed_content}</li>\n'
                    elif element_type == 'hr':
                        page_html += '<hr>\n'
                    elif element_type == 'p':
                        page_html += f'<p>{processed_content}</p>\n'
            
            page_xhtml = f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
    <title>Page {page_num}</title>
    <style>
        body {{ 
            font-size: 1em; 
            line-height: 1.6; 
            margin: 1em; 
        }}
        h2 {{ 
            font-size: 1.5em; 
            font-weight: bold; 
            margin-top: 1em; 
            margin-bottom: 0.5em; 
        }}
        h3 {{ 
            font-size: 1.3em; 
            font-weight: bold; 
            margin-top: 0.8em; 
            margin-bottom: 0.4em; 
        }}
        h4 {{ 
            font-size: 1.1em; 
            font-weight: bold; 
            margin-top: 0.6em; 
            margin-bottom: 0.3em; 
        }}
        p {{ 
            margin-bottom: 1em; 
            text-align: justify; 
        }}
        ul, ol {{ 
            margin-bottom: 1em; 
            padding-left: 2em; 
        }}
        li {{ 
            margin: 0.3em 0; 
        }}
    </style>
</head>
<body>
{page_html}</body>
</html>'''
            
            with open(os.path.join(oebps, f'page_{i+1:04d}.xhtml'), 'w', encoding='utf-8') as f:
                f.write(page_xhtml)
        
        # Create EPUB with proper structure
        with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as epub_zip:
            epub_zip.write(mimetype_path, 'mimetype', compress_type=zipfile.ZIP_STORED)
            
            for root, dirs, files in os.walk(temp_dir):
                for file in files:
                    if file == 'mimetype':
                        continue
                    file_path = os.path.join(root, file)
                    arcname = file_path[len(temp_dir)+1:]
                    epub_zip.write(file_path, arcname)
        
        return True
        
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


def txt_to_epub(input_txt: str, output_epub: str = None) -> str:
    """Convert text file to EPUB with minimal styling for iOS compatibility."""
    
    if not os.path.exists(input_txt):
        raise FileNotFoundError(f"Text file not found: {input_txt}")
    
    if not output_epub:
        output_epub = os.path.splitext(input_txt)[0] + '_simplified.epub'
    
    title = os.path.splitext(os.path.basename(input_txt))[0]
    title = title.replace('_', ' ').replace('-', ' ')
    title = ' '.join(title.split())
    
    print(f"Converting: {input_txt}")
    print(f"Title: {title}")
    
    pages_content = parse_text_file(input_txt)
    print(f"Found {len(pages_content)} pages")
    
    print(f"Creating EPUB: {output_epub}")
    create_epub3(output_epub, title, pages_content)
    
    file_size = os.path.getsize(output_epub)
    print(f"Conversion complete!")
    print(f"  Output: {output_epub}")
    print(f"  Pages: {len(pages_content)}")
    print(f"  Size: {file_size / 1024:.1f} KB")
    
    return output_epub


def main():
    """Main function with CLI support."""
    
    if len(sys.argv) < 2:
        print("""
Text to EPUB Converter - iOS Compatibility Version
===================================================

Usage:
    python txt_to_epub_simplified_ios.py <input.txt> [output.epub]

Example:
    python txt_to_epub_simplified_ios.py Chapter1toChapter6.txt book_simplified.epub

Features:
    - Handles text files with **bold markers** (removes them for compatibility)
    - Detects headings (## becomes h2, ### becomes h3)
    - Handles list items (-) and horizontal rules (---)
    - Minimal styling for optimal iOS compatibility
    - Uses standard system fonts and sizes
    """)
        sys.exit(1)
    
    input_txt = sys.argv[1]
    output_epub = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        txt_to_epub(input_txt, output_epub)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
