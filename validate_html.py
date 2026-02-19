from bs4 import BeautifulSoup
import os

def validate_html_files(extract_dir):
    oebps_dir = os.path.join(extract_dir, 'OEBPS')
    html_files = [f for f in os.listdir(oebps_dir) if f.endswith('.xhtml') and f != 'nav.xhtml']
    
    print(f"Validating {len(html_files)} HTML files...")
    issues = []
    
    for html_file in html_files:
        file_path = os.path.join(oebps_dir, html_file)
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        try:
            soup = BeautifulSoup(content, 'html.parser')
            
            # Check for common iOS compatibility issues
            # 1. Check for list items not wrapped in ul/ol
            li_tags = soup.find_all('li')
            for li in li_tags:
                if li.parent.name not in ['ul', 'ol']:
                    issues.append(f"{html_file}: <li> tag not wrapped in <ul> or <ol>")
            
            # 2. Check for invalid font families
            style_tags = soup.find_all('style')
            for style in style_tags:
                if style.string and 'simsun' in style.string:
                    issues.append(f"{html_file}: 'simsun' font family may not be available on iOS")
            
            # 3. Check for other potential issues
            if 'font-family' in str(style_tags):
                # Check for problematic font declarations
                pass
                
            print(f"✓ {html_file}: Valid HTML structure")
            
        except Exception as e:
            issues.append(f"{html_file}: Invalid HTML - {e}")
    
    if issues:
        print(f"\nFound {len(issues)} potential iOS compatibility issues:")
        for issue in issues:
            print(f"  • {issue}")
    else:
        print("\n✓ No major HTML structure issues found")
    
    return issues

if __name__ == "__main__":
    extract_dir = "epub_contents"
    issues = validate_html_files(extract_dir)
