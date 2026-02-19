"""
PDF to EPUB Converter with Color Support
Converts PDF files to EPUB format preserving text and images with colors
"""

import os
import sys
import tempfile
import shutil

# Required packages: pip install pypdf pillow ebooklib
try:
    from pypdf import PdfReader
    import ebooklib
    from ebooklib import epub
except ImportError as e:
    print("Missing required packages. Installing...")
    os.system("pip install pypdf pillow ebooklib")
    from pypdf import PdfReader
    import ebooklib
    from ebooklib import epub


def get_pdf_title_from_filename(filename: str) -> str:
    """Extract a readable title from the PDF filename."""
    name = os.path.splitext(os.path.basename(filename))[0]
    name = name.replace('_', ' ').replace('-', ' ')
    name = ' '.join(name.split())
    return name


def pdf_to_color_epub(pdf_path: str, output_path: str = None) -> str:
    """
    Convert PDF to EPUB with color preservation using pypdf.
    Extracts text and images from PDF and creates a reflowable EPUB.
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    
    if not output_path:
        output_path = os.path.splitext(pdf_path)[0] + '.epub'
    
    book_title = get_pdf_title_from_filename(pdf_path)
    book_id = f"pdf_{hash(pdf_path)}"
    
    print(f"Converting: {pdf_path}")
    print(f"Title: {book_title}")
    
    temp_dir = tempfile.mkdtemp()
    
    try:
        print("Reading PDF file...")
        reader = PdfReader(pdf_path)
        num_pages = len(reader.pages)
        print(f"Found {num_pages} pages")
        
        book = epub.EpubBook()
        book.set_identifier(book_id)
        book.set_title(book_title)
        book.set_language('en')
        
        book.add_metadata('DC', 'description', f'Converted from PDF: {os.path.basename(pdf_path)}')
        book.add_metadata('DC', 'creator', 'PDF to EPUB Converter')
        
        spine = ['nav']
        toc = []
        img_count = 0
        
        for page_num in range(num_pages):
            page = reader.pages[page_num]
            text = page.extract_text()
            
            images = []
            if '/XObject' in page['/Resources']:
                xobjects = page['/Resources']['/XObject'].get_object()
                for obj in xobjects:
                    if xobjects[obj]['/Subtype'] == '/Image':
                        try:
                            img_data = xobjects[obj].get_data()
                            img_ext = xobjects[obj].get('/Filter')
                            
                            if img_ext == '/DCTDecode':
                                ext = '.jpg'
                                media_type = 'image/jpeg'
                            elif img_ext == '/FlateDecode':
                                ext = '.png'
                                media_type = 'image/png'
                            elif img_ext == '/JPXDecode':
                                ext = '.jpg'
                                media_type = 'image/jp2'
                            else:
                                ext = '.jpg'
                                media_type = 'image/jpeg'
                            
                            img_count += 1
                            img_name = f'image_{page_num+1}_{img_count}{ext}'
                            img_path = os.path.join(temp_dir, img_name)
                            
                            with open(img_path, 'wb') as img_file:
                                img_file.write(img_data)
                            
                            images.append({
                                'name': img_name,
                                'path': img_path,
                                'media_type': media_type
                            })
                        except Exception as e:
                            pass
            
            for img in images:
                with open(img['path'], 'rb') as f:
                    img_content = f.read()
                
                img_item = epub.EpubItem(
                    uid=img['name'],
                    file_name=img['name'],
                    media_type=img['media_type'],
                    content=img_content
                )
                book.add_item(img_item)
            
            html_parts = []
            
            for img in images:
                html_parts.append(f'<p><img src="{img["name"]}" alt="Image" style="max-width:100%; height:auto;"/></p>')
            
            if text:
                text = text.strip()
                if text:
                    text = text.replace('&', '&').replace('<', '<').replace('>', '>')
                    text = text.replace('\n\n', '</p><p>').replace('\n', '<br/>')
                    html_parts.append(f'<p>{text}</p>')
            
            # Always have content
            if not html_parts:
                html_parts = ['<p>Page with no extractable content</p>']
            
            body_content = ''.join(html_parts)
            
            html_content = '''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
    <meta charset="UTF-8"/>
    <title>Page ''' + str(page_num + 1) + '''</title>
    <style type="text/css">
        body { 
            font-family: 'Times New Roman', serif; 
            font-size: 1em; 
            line-height: 1.6;
            margin: 1em;
            color: #333;
        }
        p { margin-bottom: 0.5em; }
        img { max-width: 100%; height: auto; }
    </style>
</head>
<body>
    ''' + body_content + '''
</body>
</html>'''
            
            # Create chapter
            chapter = epub.EpubHtml(
                title='Page ' + str(page_num + 1),
                file_name='page_{:04d}.xhtml'.format(page_num + 1),
                lang='en'
            )
            # Use property setter for content
            chapter.content = html_content
            
            # Debug: print first chapter content
            if page_num == 0:
                print(f"Debug: First chapter content length: {len(html_content)}")
                print(f"Debug: Chapter content after set: {chapter.content[:100] if hasattr(chapter, 'content') and chapter.content else 'NO CONTENT ATTR'}")
                print(f"Debug: Chapter body content: {chapter.get_body_content()[:200] if chapter.get_body_content() else 'EMPTY'}")
            
            book.add_item(chapter)
            spine.append(chapter)
            toc.append((epub.Link(
                'page_{:04d}.xhtml'.format(page_num + 1),
                'Page ' + str(page_num + 1),
                'page_' + str(page_num + 1)
            )))
            
            if (page_num + 1) % 10 == 0:
                print(f"  Processed {page_num + 1} pages...")
        
        book.spine = spine
        book.toc = tuple(toc)
        book.add_item(epub.EpubNcx())
        book.add_item(epub.EpubNav())
        
        # Debug: check items
        print(f"Debug: Number of items in book: {len(book.items)}")
        for item in book.items:
            print(f"  - {item.get_name()}: {item.get_type()}")
        
        print(f"Debug: Spine length: {len(spine)}")
        print(f"Debug: TOC length: {len(toc)}")
        
        print(f"Writing EPUB: {output_path}")
        try:
            epub.write_epub(output_path, book, {})
        except Exception as write_err:
            print(f"Error during write: {write_err}")
            import traceback
            traceback.print_exc()
            raise
        
        file_size = os.path.getsize(output_path)
        print(f"Conversion complete!")
        print(f"  Output: {output_path}")
        print(f"  Pages: {num_pages}")
        print(f"  Images extracted: {img_count}")
        print(f"  Size: {file_size / 1024:.1f} KB")
        
        return output_path
        
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


def convert_folder(folder_path: str, output_folder: str = None):
    """Convert all PDF files in a folder to EPUB."""
    
    if not os.path.exists(folder_path):
        print(f"Folder not found: {folder_path}")
        return
    
    if not output_folder:
        output_folder = folder_path
    
    pdf_files = []
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            if file.lower().endswith('.pdf'):
                pdf_files.append(os.path.join(root, file))
    
    if not pdf_files:
        print("No PDF files found!")
        return
    
    print(f"Found {len(pdf_files)} PDF file(s)")
    print("-" * 50)
    
    success_count = 0
    for i, pdf_path in enumerate(pdf_files, 1):
        print(f"\n[{i}/{len(pdf_files)}] Converting: {os.path.basename(pdf_path)}")
        try:
            epub_filename = os.path.splitext(os.path.basename(pdf_path))[0] + '.epub'
            epub_path = os.path.join(output_folder, epub_filename)
            pdf_to_color_epub(pdf_path, epub_path)
            success_count += 1
        except Exception as e:
            print(f"Error: {e}")
    
    print("\n" + "=" * 50)
    print(f"Conversion complete: {success_count}/{len(pdf_files)} files converted")


def main():
    """Main function with CLI support."""
    
    if len(sys.argv) < 2:
        print("""
PDF to EPUB Converter with Color Support
==========================================

Usage:
    python pdf_to_epub.py <input.pdf> [output.epub]
    python pdf_to_epub.py --folder <folder_path>

Examples:
    python pdf_to_epub.py book.pdf
    python pdf_to_epub.py book.pdf output.epub
    python pdf_to_epub.py --folder ./pdfs
        """)
        sys.exit(1)
    
    if sys.argv[1] == '--folder':
        folder_path = sys.argv[2] if len(sys.argv) > 2 else '.'
        convert_folder(folder_path)
        return
    
    input_pdf = sys.argv[1]
    output_epub = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        pdf_to_color_epub(input_pdf, output_epub)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
