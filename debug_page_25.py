import pdfplumber

def check_page_25():
    with pdfplumber.open("A-Frequency-Dictionary-Of-Dutch-Core-Vocabulary-For-Learners.pdf") as pdf:
        page = pdf.pages[24] # Page 25
        text = page.extract_text(x_tolerance=1)
        
        print("--- Page 25 Extract ---")
        lines = text.split('\n')
        for line in lines:
            if line.startswith('7 ') or line.startswith('8 ') or 'het' in line or 'een' in line:
               # Print context
               if len(line) < 200: # avoid printing huge paragraphs
                   print(line)

if __name__ == "__main__":
    check_page_25()
