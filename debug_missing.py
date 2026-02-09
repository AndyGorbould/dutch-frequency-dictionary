import pdfplumber

def check_missing_entries():
    with pdfplumber.open("A-Frequency-Dictionary-Of-Dutch-Core-Vocabulary-For-Learners.pdf") as pdf:
        # Scan pages 35-45 and 50-60
        # Just scan all and print match
        for i in range(24, 116):
            page = pdf.pages[i]
            text = page.extract_text(x_tolerance=1)
            if not text: continue
            for line in text.split('\n'):
                if line.startswith('147 ') or line.startswith('248 '):
                    print(f"Page {i+1}: {line}")

if __name__ == "__main__":
    check_missing_entries()
