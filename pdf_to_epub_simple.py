"""
Simple PDF to EPUB Converter
Converts PDF to EPUB ebook format using Calibre's ebook-convert
"""

import os
import sys
import subprocess


def convert_pdf_to_epub(input_pdf: str, output_epub: str = None) -> str:
    """
    Convert PDF to EPUB using Calibre's ebook-convert command.
    
    Args:
        input_pdf: Path to input PDF file
        output_epub: Path for output EPUB file (optional)
    
    Returns:
        Path to created EPUB file
    """
    if not os.path.exists(input_pdf):
        raise FileNotFoundError(f"PDF file not found: {input_pdf}")
    
    if not output_epub:
        output_epub = os.path.splitext(input_pdf)[0] + '.epub'
    
    print(f"Converting: {input_pdf}")
    print(f"Output: {output_epub}")
    
    try:
        # Try using Calibre's ebook-convert
        result = subprocess.run(
            ['ebook-convert', input_pdf, output_epub],
            capture_output=True,
            text=True,
            timeout=300
        )
        
        if result.returncode == 0:
            file_size = os.path.getsize(output_epub)
            print(f"✓ Conversion complete!")
            print(f"  Size: {file_size / 1024:.1f} KB")
            return output_epub
        else:
            print(f"Error: {result.stderr}")
            raise Exception("Calibre conversion failed")
            
    except FileNotFoundError:
        # Calibre not installed, try alternative
        raise Exception("Calibre not found. Please install Calibre from https://calibre-ebook.com/")


def main():
    """Main function with CLI support."""
    
    if len(sys.argv) < 2:
        print("""
PDF to EPUB Converter (using Calibre)
=====================================

Usage:
    python pdf_to_epub_simple.py <input.pdf> [output.epub]

Example:
    python pdf_to_epub_simple.py book.pdf output.epub

Note: Requires Calibre to be installed.
      Download from: https://calibre-ebook.com/download
        """)
        sys.exit(1)
    
    input_pdf = sys.argv[1]
    output_epub = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        convert_pdf_to_epub(input_pdf, output_epub)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
