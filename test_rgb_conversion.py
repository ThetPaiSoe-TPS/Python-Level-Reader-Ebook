import fitz

def rgb_to_hex(color: int) -> str:
    """Convert PDF color (RGB) from integer to hex string."""
    r = (color >> 16) & 0xFF
    g = (color >> 8) & 0xFF
    b = color & 0xFF
    return f"#{r:02X}{g:02X}{b:02X}"

# Test colors from PsychicBookChapter1toChapter6.pdf
colors_to_test = [
    # Color codes from first page
    1710618,
    2894892
]

for color in colors_to_test:
    hex_color = rgb_to_hex(color)
    print(f"Color {color} -> Hex {hex_color}")
