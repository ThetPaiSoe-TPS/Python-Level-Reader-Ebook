import fitz

def test_pdf_colors():
    doc = fitz.open("PsychicBookChapter1toChapter6.pdf")
    page = doc[0]
    
    data = page.get_text("dict")
    print(f"Page {page.number + 1} - Text Spans:")
    print("=" * 60)
    
    for block in data['blocks']:
        if 'lines' in block:
            for line in block['lines']:
                for span in line['spans']:
                    print(f"Text: '{span['text']}'")
                    print(f"  Font Size: {span['size']:.2f}")
                    print(f"  Color: {span['color']}")
                    print(f"  Font: {span['font']}")
                    print("-" * 40)
    
    doc.close()

if __name__ == "__main__":
    test_pdf_colors()
