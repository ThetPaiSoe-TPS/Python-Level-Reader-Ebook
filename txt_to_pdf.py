"""
Text to PDF Converter - LIKE A REAL BOOK (FIXED)
Reads a .txt file with markdown-style formatting and generates a PDF that looks like a physical book
"""

import re
import os
import random
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, XPreformatted
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.platypus.flowables import Flowable


def collect_bold_words(text):
    """First pass: collect all bold words and assign colors to unique words."""
    bold_words = []
    
    # Find all bold words in order
    pattern = r'\*\*([^*]+)\*\*'
    for match in re.finditer(pattern, text):
        word = match.group(1)
        bold_words.append({
            'word': word,
            'lower_word': word.lower(),
            'position': match.start()
        })
    
    # Assign colors to unique words (case-insensitive)
    bg_colors = ['#FFF59D', '#A5D6A7', '#90CAF9', '#FFAB91', '#CE93D8']
    word_color_map = {}
    color_idx = 0
    
    for item in bold_words:
        lower = item['lower_word']
        if lower not in word_color_map:
            word_color_map[lower] = bg_colors[color_idx % len(bg_colors)]
            color_idx += 1
    
    return bold_words, word_color_map


def parse_text_file(text, word_color_map):
    """Parse text file and extract elements with color mapping."""
    elements = []
    lines = text.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # Check for h2 (## heading)
        if line.startswith('## '):
            elements.append({
                'type': 'h2',
                'content': line[3:].strip()
            })
        # Check for h3 (### heading)
        elif line.startswith('### '):
            elements.append({
                'type': 'h3',
                'content': line[4:].strip()
            })
        # Check for h4 (#### heading)
        elif line.startswith('#### '):
            elements.append({
                'type': 'h4',
                'content': line[5:].strip()
            })
        # Check for bold text (**text**)
        elif '**' in line:
            parts = re.split(r'(\*\*[^*]+\*\*)', line)
            bold_elements = []
            for part in parts:
                if part.startswith('**') and part.endswith('**'):
                    word = part[2:-2]
                    # Get color from map (case-insensitive)
                    bg_color = word_color_map.get(word.lower(), '#FFF59D')
                    bold_elements.append({
                        'type': 'bold',
                        'content': word,
                        'bg_color': bg_color
                    })
                elif part.strip():
                    bold_elements.append({
                        'type': 'normal',
                        'content': part
                    })
            if bold_elements:
                elements.append({
                    'type': 'mixed',
                    'content': bold_elements
                })
        # Regular text
        else:
            elements.append({
                'type': 'normal',
                'content': line
            })
    
    return elements


class InlineHighlightedText(Flowable):
    """Custom flowable that draws inline text with background color.
    This works like a character but with background."""
    
    def __init__(self, text, bg_color):
        self.text = text
        if isinstance(bg_color, str):
            self.bg_color = HexColor(bg_color)
        else:
            self.bg_color = bg_color
        self.font_size = 12
        # Width calculation - using actual font metrics
        self.width = len(text) * 6 + 4  # Approximate width
        self.height = self.font_size + 2
    
    def wrap(self, availWidth, availHeight):
        return (self.width, self.height)
    
    def draw(self):
        c = self.canv
        # Draw background rectangle
        c.setFillColor(self.bg_color)
        c.rect(0, 0, self.width, self.height, fill=1, stroke=0)
        # Draw text
        c.setFillColor(HexColor('#000000'))
        c.setFont("Times-Roman", self.font_size)
        c.drawString(2, 3, self.text)


class HighlightedText(Flowable):
    """Custom flowable for highlighted text - creates inline background color."""
    
    def __init__(self, text, bg_color):
        self.text = text
        # Convert string to HexColor if needed
        if isinstance(bg_color, str):
            self.bg_color = HexColor(bg_color)
        else:
            self.bg_color = bg_color
        self.font_size = 12
        # Calculate width based on actual character measurements
        self.width = len(text) * 7 + 8  # Approximate character width
        self.height = self.font_size + 4
    
    def wrap(self, availWidth, availHeight):
        return (self.width, self.height)
    
    def draw(self):
        c = self.canv
        # Draw background rectangle
        c.setFillColor(self.bg_color)
        c.rect(0, 0, self.width, self.height, fill=1, stroke=0)
        # Draw text in black
        c.setFillColor(HexColor('#000000'))
        c.setFont("Times-Roman", self.font_size)
        c.drawString(4, 5, self.text)


def create_book_pdf(input_file, output_file, book_title=None):
    """Create a book-style PDF from text file."""
    # Read the text file
    with open(input_file, 'r', encoding='utf-8') as f:
        text = f.read()
    
    # First pass: collect bold words and assign colors
    bold_words, word_color_map = collect_bold_words(text)
    
    # Parse the text with color mapping
    elements = parse_text_file(text, word_color_map)
    
    # Use first H2 as title if not provided
    if not book_title:
        book_title = "My Book"
        for elem in elements:
            if elem['type'] == 'h2':
                book_title = elem['content'][:30]
                break
    
    # Create PDF
    doc = SimpleDocTemplate(
        output_file,
        pagesize=letter,
        rightMargin=80,
        leftMargin=80,
        topMargin=80,
        bottomMargin=60
    )
    
    # Colors
    heading_color = HexColor('#1a1a1a')
    ink_color = HexColor('#2C2C2C')
    
    # Title Style
    title_style = ParagraphStyle(
        'BookTitle',
        fontName='Times-Bold',
        fontSize=28,
        textColor=heading_color,
        spaceAfter=25,
        spaceBefore=20,
        alignment=TA_CENTER,
        leading=34
    )
    
    # H2 Style
    h2_style = ParagraphStyle(
        'BookH2',
        fontName='Times-Bold',
        fontSize=20,
        textColor=heading_color,
        spaceAfter=20,
        spaceBefore=20,
        alignment=TA_LEFT,
        leading=24
    )
    
    # H3 Style
    h3_style = ParagraphStyle(
        'BookH3',
        fontName='Times-Bold',
        fontSize=16,
        textColor=heading_color,
        spaceAfter=15,
        spaceBefore=15,
        alignment=TA_LEFT,
        leading=20
    )
    
    # H4 Style (no color - just plain heading)
    h4_style = ParagraphStyle(
        'BookH4',
        fontName='Times-Bold',
        fontSize=14,
        textColor=heading_color,
        spaceAfter=12,
        spaceBefore=12,
        alignment=TA_LEFT,
        leading=18
    )
    
    # Body text
    body_style = ParagraphStyle(
        'BookBody',
        fontName='Times-Roman',
        fontSize=12,
        textColor=ink_color,
        spaceAfter=12,
        spaceBefore=0,
        alignment=TA_LEFT,
        leading=18,
        firstLineIndent=30
    )
    
    # Background colors
    bg_colors = ['#FFF59D', '#A5D6A7', '#90CAF9', '#FFAB91', '#CE93D8']
    
    # Build story
    story = []
    
    # Add title
    story.append(Paragraph(book_title, title_style))
    story.append(Spacer(1, 30))
    
    for elem in elements:
        if elem['type'] == 'h2':
            story.append(Spacer(1, 20))
            story.append(Paragraph(elem['content'], h2_style))
            story.append(Spacer(1, 5))
        elif elem['type'] == 'h3':
            story.append(Paragraph(elem['content'], h3_style))
        elif elem['type'] == 'h4':
            story.append(Paragraph(elem['content'], h4_style))
        elif elem['type'] == 'mixed':
            # Build paragraph with highlighted text using HighlightedText flowable
            para_parts = []
            for part in elem['content']:
                if part['type'] == 'bold':
                    bg_color = part['bg_color']
                    # Use font tag with backcolor - this is supported in ReportLab
                    para_parts.append(f'<font backcolor="{bg_color}">{part["content"]}</font>')
                else:
                    para_parts.append(part['content'])
            
            combined_text = ''.join(para_parts)
            
            # Use Paragraph with font backcolor
            story.append(Paragraph(combined_text, body_style))
            story.append(Spacer(1, 8))
        elif elem['type'] == 'normal':
            story.append(Paragraph(elem['content'], body_style))
    
    # Add end page
    story.append(PageBreak())
    story.append(Spacer(1, 100))
    story.append(Paragraph("— End of Book —", title_style))
    
    # Build PDF with page numbers
    doc.build(story)
    
    print(f"Book-style PDF created: {output_file}")


def main():
    """Main function."""
    import sys
    
    if len(sys.argv) >= 3:
        input_file = sys.argv[1]
        output_file = sys.argv[2]
    elif len(sys.argv) == 2:
        input_file = sys.argv[1]
        output_file = None
    else:
        print("Usage: python txt_to_pdf.py input.txt output.pdf")
        return
    
    if not output_file:
        output_file = os.path.splitext(input_file)[0] + '_book.pdf'
    
    if not os.path.exists(input_file):
        print(f"Error: File '{input_file}' not found!")
        return
    
    create_book_pdf(input_file, output_file)


if __name__ == "__main__":
    main()