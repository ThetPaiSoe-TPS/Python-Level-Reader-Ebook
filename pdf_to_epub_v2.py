"""
PDF to EPUB Converter using PyMuPDF
Converts PDF to EPUB ebook format
"""

import os
import sys
import zipfile
import tempfile
import shutil
from pathlib import Path

# Try to import required libraries
try:
    import fitz  # PyMuPDF
except ImportError:
    print("Installing PyMuPDF...")
    os.system("pip install pymupdf")
    import fitz


def create_epub(output_path: str, title: str, pages_content: list):
    """
    Create an EPUB file from pages content.
    """
    temp_dir = tempfile.mkdtemp()
    
    try:
        # Create META-INF directory
        meta_inf = os.path.join(temp_dir, 'META-INF')
        os.makedirs(meta_inf)
        
        # Create OEBPS directory
        oebps = os.path.join(temp_dir, 'OEBPS')
        os.makedirs(oebps)
        
        # Create mimetype file
        with open(os.path.join(temp_dir, 'mimetype'), 'w', encoding='utf-8') as f:
            f.write('application/epub+zip')
        
        # Create container.xml
        with open(os.path.join(meta_inf, 'container.xml'), 'w', encoding='utf-8') as f:
            f.write('''<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
    <rootfiles>
        <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
    </rootfiles>
</container>''')
        
        # Create content.opf
        spine_items = []
        manifest_items = []
        
        for i, (page_num, text) in enumerate(pages_content):
            filename = f"page_{i+1:04d}.xhtml"
            manifest_items.append(f'        <item id="page{i+1}" href="{filename}" media-type="application/xhtml+xml"/>')
            spine_items.append(f'        <itemref idref="page{i+1}"/>')
        
        manifest_str = '\n'.join(manifest_items)
        spine_str = '\n'.join(spine_items)
        
        opf_content = f'''<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="2.0" unique-identifier="bookid">
    <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
        <dc:title>{title}</dc:title>
        <dc:language>en</dc:language>
        <dc:identifier id="bookid" opf:scheme="UUID">urn:uuid:12345678-1234-1234-1234-123456789012</dc:identifier>
    </metadata>
    <manifest>
        <item id="nav" href="toc.ncx" media-type="application/x-dtbncx+xml"/>
        <item id="navdoc" href="nav.xhtml" media-type="application/xhtml+xml"/>
{manifest_str}
    </manifest>
    <spine toc="nav">
{spine_str}
    </spine>
</package>'''
        
        with open(os.path.join(oebps, 'content.opf'), 'w', encoding='utf-8') as f:
            f.write(opf_content)
        
        # Create toc.ncx
        nav_points = []
        for i, (page_num, text) in enumerate(pages_content):
            nav_points.append(f'''        <navPoint id="navPoint{i+1}" playOrder="{i+1}">
            <navLabel>
                <text>Page {page_num}</text>
            </navLabel>
            <content src="page_{i+1:04d}.xhtml"/>
        </navPoint>''')
        
        nav_str = '\n'.join(nav_points)
        
        ncx_content = f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE ncx PUBLIC "-//NISO//DTD ncx 2005-1//EN" "http://www.daisy.org/z3986/2005/ncx-2005-1.dtd">
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">
    <head>
        <meta name="dtb:uid" content="urn:uuid:12345678-1234-1234-1234-123456789012"/>
        <meta name="dtb:depth" content="1"/>
        <meta name="dtb:totalPageCount" content="{len(pages_content)}"/>
    </head>
    <docTitle>
        <text>{title}</text>
    </docTitle>
    <navMap>
{nav_str}
    </navMap>
</ncx>'''
        
        with open(os.path.join(oebps, 'toc.ncx'), 'w', encoding='utf-8') as f:
            f.write(ncx_content)
        
        # Create nav.xhtml
        nav_xhtml = '''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.1//EN" "http://www.w3.org/TR/xhtml11/DTD/xhtml11.dtd">
<html xmlns="http://www.w3.org/1999/xhtml">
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
    <h1>Table of Contents</h1>
    <ol>'''
        
        for i, (page_num, text) in enumerate(pages_content):
            first_line = text.strip().split('\n')[0][:50] if text.strip() else f"Page {page_num}"
            nav_xhtml += f'\n        <li><a href="page_{i+1:04d}.xhtml">{first_line}</a></li>'
        
        nav_xhtml += '''
    </ol>
</body>
</html>'''
        
        with open(os.path.join(oebps, 'nav.xhtml'), 'w', encoding='utf-8') as f:
            f.write(nav_xhtml)
        
        # Create page files
        for i, (page_num, text) in enumerate(pages_content):
            text = text.replace('&', '&').replace('<', '<').replace('>', '>')
            text = text.replace('\n', '<br/>\n')
            
            page_xhtml = f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.1//EN" "http://www.w3.org/TR/xhtml11/DTD/xhtml11.dtd">
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
    <title>Page {page_num}</title>
    <style>
        body {{ font-family: 'Times New Roman', serif; font-size: 1em; line-height: 1.6; margin: 1em; color: #333; }}
        p {{ margin-bottom: 0.5em; text-align: justify; }}
    </style>
</head>
<body>
    <p>{text}</p>
</body>
</html>'''
            
            with open(os.path.join(oebps, f'page_{i+1:04d}.xhtml'), 'w', encoding='utf-8') as f:
                f.write(page_xhtml)
        
        # Create the EPUB zip file
        with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as epub_zip:
            epub_zip.write(os.path.join(temp_dir, 'mimetype'), 'mimetype', compress_type=zipfile.ZIP_STORED)
            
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
    
    pages_content = []
    
    for page_num in range(num_pages):
        page = doc[page_num]
        text = page.get_text()
        text = text.strip()
        
        if not text:
            text = f"[Page {page_num + 1} - No text content]"
        
        pages_content.append((page_num + 1, text))
        
        if (page_num + 1) % 10 == 0:
            print(f"  Processed {page_num + 1} pages...")
    
    doc.close()
    
    print(f"Creating EPUB: {output_epub}")
    create_epub(output_epub, title, pages_content)
    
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
PDF to EPUB Converter
====================

Usage:
    python pdf_to_epub_v2.py <input.pdf> [output.epub]

Example:
    python pdf_to_epub_v2.py book.pdf output.epub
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
