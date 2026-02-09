import pdfplumber

def investigate_page(pdf_path, page_nums):
    with pdfplumber.open(pdf_path) as pdf:
        print(f"Total pages: {len(pdf.pages)}")
        
        for p_num in page_nums:
            idx = p_num - 1
            try:
                page = pdf.pages[idx]
                width = page.width
                height = page.height
                
                # Split columns
                left_bbox = (0, 0, width/2, height)
                right_bbox = (width/2, 0, width, height)
                
                left_text = page.within_bbox(left_bbox).extract_text()
                right_text = page.within_bbox(right_bbox).extract_text()
                
                print(f"--- Page {p_num} (index {idx}) Left ---")
                print(left_text[:300] + "..." if left_text else "None") 
                print(f"--- Page {p_num} (index {idx}) Right ---")
                print(right_text[:300] + "..." if right_text else "None")
                print("-" * 20)
            except IndexError:
                print(f"Page index {idx} not found")

if __name__ == "__main__":
    # Check 25 (start) and 116 (end)
    investigate_page("A-Frequency-Dictionary-Of-Dutch-Core-Vocabulary-For-Learners.pdf", [25, 116])
