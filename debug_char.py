import pdfplumber

def debug():
    with pdfplumber.open("afdod.pdf") as pdf:
        page = pdf.pages[17]
        left = page.within_bbox((0, 0, page.width/2, page.height)).extract_text()
        lines = left.split('\n')
        for i, line in enumerate(lines):
            stripped = line.strip()
            if "De meisjes" in stripped:
                print(f"Line {i}: {repr(stripped)}")
                print(f"First char: {hex(ord(stripped[0]))}")

if __name__ == "__main__":
    debug()
