"""Test script to check if ReportLab supports font backcolor."""

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT

# Create PDF
doc = SimpleDocTemplate("test_bg.pdf", pagesize=letter)

# Style
style = ParagraphStyle(
    'TestStyle',
    fontName='Times-Roman',
    fontSize=12,
    textColor=HexColor('#000000'),
    alignment=TA_LEFT,
)

# Test 1: Using font tag with backcolor
story = []
story.append(Paragraph("Test 1: <font backcolor='#FFF59D'>Yellow background</font> in paragraph", style))
story.append(Spacer(1, 20))

# Test 2: Using bg tag
story.append(Paragraph("Test 2: <bg color='#A5D6A7'>Green background</bg> in paragraph", style))
story.append(Spacer(1, 20))

# Test 4: Simple paragraph without any formatting
story.append(Paragraph("Test 4: Just plain text to compare", style))

doc.build(story)
print("Test PDF created: test_bg.pdf")
