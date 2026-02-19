"""
PDF to EPUB Converter - Final Version with Heading Detection
Using PyMuPDF for text extraction and standard EPUB structure
"""

import os
import sys
import zipfile
import tempfile
import shutil
from datetime import datetime

# Try to import required libraries
try:
    import fitz  # PyMuPDF
except ImportError:
    print("Installing PyMuPDF...")
    os.system("pip install pymupdf")
    import fitz


def rgb_to_hex(color: int) -> str:
    """Convert PDF color (RGB) from integer to hex string."""
    r = (color >> 16) & 0xFF
    g = (color >> 8) & 0xFF
    b = color & 0xFF
    return f"#{r:02X}{g:02X}{b:02X}"


def detect_heading(text: str, font_size: float, base_size: float, size_to_level: dict) -> tuple:
    """
    Detect if text is a heading based on font size and return (heading_type, formatted_text)
    heading_type can be 'h2', 'h3', 'h4', or None
    """
    if font_size > base_size and font_size in size_to_level:
        level = size_to_level[font_size]
        return level, f'<{level}>{text}</{level}>'
    return None, text


def process_blocks(blocks_info, base_size, size_to_level):
    """
    Process blocks and format paragraphs and headings based on font size and color.
    """
    paragraph_html = ''
    for spans_info in blocks_info:
        # Skip empty spans
        if not spans_info:
            continue
            
        block_html = ''
        for span_text, span_size, span_color in spans_info:
            text = span_text.strip()
            if not text:
                continue
                
            hex_color = rgb_to_hex(span_color)
            
            # Apply color if not default black - use !important to override reader defaults
            if hex_color.lower() != "#000000":
                span_html = f'<span style="color: {hex_color} !important; -webkit-text-fill-color: {hex_color} !important;">{text}</span>'
            else:
                span_html = text
                
            block_html += span_html
            
        # Check if this block could be a heading
        # First, get the dominant font size for the block
        block_sizes = [size for _, size, _ in spans_info if size > 0]
        if block_sizes:
            block_size = max(block_sizes)
            # Concatenate all text in the block
            full_text = ''.join([text for text, _, _ in spans_info])
            
            heading_type, heading_html = detect_heading(full_text, block_size, base_size, size_to_level)
            if heading_type:
                paragraph_html += heading_html + '\n'
            else:
                para_formatted = block_html.replace('\n', '<br/>')
                paragraph_html += f'<p>{para_formatted}</p>\n'
                
    return paragraph_html


def create_epub3(output_path: str, title: str, pages_content: list, base_size: float, size_to_level: dict):
    """
    Create an EPUB 3 file from pages content.
    """
    temp_dir = tempfile.mkdtemp()
    
    try:
        # Create META-INF directory
        meta_inf = os.path.join(temp_dir, 'META-INF')
        os.makedirs(meta_inf)
        
        # Create OEBPS directory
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
        for i, (page_num, blocks_info) in enumerate(pages_content):
            filename = f"page_{i+1:04d}.xhtml"
            manifest_items.append(f'        <item id="page{i+1}" href="{filename}" media-type="application/xhtml+xml"/>')
            spine_items.append(f'        <itemref idref="page{i+1}"/>')
        
        # Create content.opf (EPUB 3 format)
        opf_content = f'''<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid">
    <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
        <dc:title>{title}</dc:title>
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
        for i, (page_num, blocks_info) in enumerate(pages_content):
            if blocks_info:
                first_text = ''.join([text for text, _, _ in blocks_info[0]]).strip()
                first_line = first_text.split('\n')[0][:50] if first_text else f"Page {page_num}"
            else:
                first_line = f"Page {page_num}"
            nav_items.append(f'        <li><a href="page_{i+1:04d}.xhtml">{first_line}</a></li>')
        
        nav_xhtml = '''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">
<head>
    <title>Table of Contents</title>
    <style>
        body { font-family: serif; margin: 1em; }
        h1 { text-align: center; }
        ol { list-style-type: none; padding-left: 0; }
        li { margin: 0.5em 0; }
        a { text-decoration: none; color: #333; }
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
        
        # Create page files with heading detection and text color
        for i, (page_num, blocks_info) in enumerate(pages_content):
            paragraph_html = process_blocks(blocks_info, base_size, size_to_level)
            
            page_xhtml = f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
    <title>Page {page_num}</title>
    <style>
        /* Disable reader text color overrides */
        body {{ 
            font-family: 'Times New Roman', serif; 
            font-size: 1em; 
            line-height: 1.6; 
            margin: 1em; 
            color: #333 !important; 
            -webkit-text-fill-color: #333 !important;
        }}
        h2 {{ 
            font-size: 1.5em; 
            font-weight: bold; 
            margin-top: 1em; 
            margin-bottom: 0.5em; 
            color: #000 !important;
            -webkit-text-fill-color: #000 !important;
        }}
        h3 {{ 
            font-size: 1.3em; 
            font-weight: bold; 
            margin-top: 0.8em; 
            margin-bottom: 0.4em; 
            color: #111 !important;
            -webkit-text-fill-color: #111 !important;
        }}
        h4 {{ 
            font-size: 1.1em; 
            font-weight: bold; 
            margin-top: 0.6em; 
            margin-bottom: 0.3em; 
            color: #222 !important;
            -webkit-text-fill-color: #222 !important;
        }}
        p {{ margin-bottom: 1em; text-align: justify; }}
        /* Ensure spans retain their colors */
        span {{
            color: inherit !important;
            -webkit-text-fill-color: inherit !important;
        }}
    </style>
</head>
<body>
{paragraph_html}</body>
</html>'''
            
            with open(os.path.join(oebps, f'page_{i+1:04d}.xhtml'), 'w', encoding='utf-8') as f:
                f.write(page_xhtml)
        
        # Create EPUB with proper structure
        with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as epub_zip:
            # Add mimetype first (must be uncompressed)
            epub_zip.write(mimetype_path, 'mimetype', compress_type=zipfile.ZIP_STORED)
            
            # Add all other files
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


def pdf_to_epub(input_pdf: str, output_epub: str = None) -> str:
    """Convert PDF to EPUB."""
    if not os.path.exists(input_pdf):
        raise FileNotFoundError(f"PDF file not found: {input_pdf}")
    
    if not output_epub:
        output_epub = os.path.splitext(input_pdf)[0] + '.epub'
    
    title = os.path.splitext(os.path.basename(input_pdf))[0]
    title = title.replace('_', ' ').replace('-', ' ')
    title = ' '.join(title.split())
    
    print(f"Converting: {input_pdf}")
    print(f"Title: {title}")
    
    doc = fitz.open(input_pdf)
    num_pages = len(doc)
    print(f"Found {num_pages} pages")
    
    font_sizes = []
    pages_content = []
    
    for page_num in range(num_pages):
        page = doc[page_num]
        
        data = page.get_text("dict")
        blocks_info = []
        for block in data['blocks']:
            if 'lines' in block:
                spans_info = []
                for line in block['lines']:
                    for span in line['spans']:
                        span_text = span['text']
                        span_size = span['size']
                        span_color = span.get('color', 0)
                        font_sizes.append(span_size)
                        spans_info.append((span_text, span_size, span_color))
                blocks_info.append(spans_info)
        
        pages_content.append((page_num + 1, blocks_info))
        
        if (page_num + 1) % 10 == 0:
            print(f"  Processed {page_num + 1} pages...")
    
    doc.close()
    
    base_size = max(set(font_sizes), key=font_sizes.count) if font_sizes else 12.0
    heading_sizes = sorted(set(s for s in font_sizes if s > base_size), reverse=True)
    size_to_level = {size: f'h{2+i}' for i, size in enumerate(heading_sizes[:3])}
    
    print(f"Creating EPUB: {output_epub}")
    create_epub3(output_epub, title, pages_content, base_size, size_to_level)
    
    file_size = os.path.getsize(output_epub)
    print(f"Conversion complete!")
    print(f"  Output: {output_epub}")
    print(f"  Pages: {num_pages}")
    print(f"  Size: {file_size / 1024:.1f} KB")
    
    return output_epub


def main():
    """Main function with CLI support."""
    
    if len(sys.argv) < 2:
        print("""
PDF to EPUB Converter (EPUB 3) - with Heading Detection
=====================================================

Usage:
    python pdf_to_epub_final.py <input.pdf> [output.epub]

Example:
    python pdf_to_epub_final.py book.pdf output.epub

Features:
    - Detects headings (H2, H3, H4) based on font size from PDF
    - Preserves paragraph structure
    - Formats headings with bold and larger font sizes in EPUB
    - Preserves text colors from the original PDF
        """)
        sys.exit(1)
    
    input_pdf = sys.argv[1]
    output_epub = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        pdf_to_epub(input_pdf, output_epub)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
