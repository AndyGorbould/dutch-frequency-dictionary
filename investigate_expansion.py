import pdfplumber

def investigate_range(pdf_path, page_nums):
    with pdfplumber.open(pdf_path) as pdf:
        for p_num in page_nums:
            idx = p_num - 1
            try:
                page = pdf.pages[idx]
                text = page.extract_text(x_tolerance=1)
                print(f"--- Page {p_num} (index {idx}) ---")
                if text:
                    lines = text.split('\n')
                    # Print first 5 and last 5 lines
                    print("\n".join(lines[:10]))
                    print("...")
                    print("\n".join(lines[-10:]))
                else:
                    print("No text found.")
                print("-" * 20)
            except IndexError:
                print(f"Page index {idx} not found")

if __name__ == "__main__":
    investigate_range("A-Frequency-Dictionary-Of-Dutch-Core-Vocabulary-For-Learners.pdf", [117, 221])
