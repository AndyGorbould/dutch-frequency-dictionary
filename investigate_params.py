import pdfplumber

def check_params():
    with pdfplumber.open("A-Frequency-Dictionary-Of-Dutch-Core-Vocabulary-For-Learners.pdf") as pdf:
        page = pdf.pages[24] # Page 25
        
        print("--- Standard Extract ---")
        print(page.extract_text()[:500])
        
        print("\n--- Increased x_tolerance (2) ---")
        print(page.extract_text(x_tolerance=2)[:500]) # Default is usually 3? No, default is 3. If words merge, we need SMALLER check? 
        # If "de" and "art" merge, it means the gap is smaller than x_tolerance. 
        # So we should REDUCE x_tolerance to force separation?
        # Or maybe it's the opposite?
        # If gap < x_tolerance, it merges. So we need to lower x_tolerance to say "even a small gap is a space".
        
        print("\n--- Reduced x_tolerance (1) ---")
        print(page.extract_text(x_tolerance=1)[:500])
        
        print("\n--- Physical Layout ---")
        # Let's inspect words directly for one line
        words = page.extract_words()
        # Find words near top
        for w in words[:20]:
            print(w)

if __name__ == "__main__":
    check_params()
