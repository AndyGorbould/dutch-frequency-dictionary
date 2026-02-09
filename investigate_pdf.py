import pdfplumber


def investigate_page(pdf_path, page_num):
    with pdfplumber.open(pdf_path) as pdf:
        # Page 18 is likely index 17 or 18.
        # User said "first example ... on page 18". 
        # In my previous dump, I saw "15 de art the" in the output which matches the user example.
        # So whatever page I dumped was correct.
        
        # We need to detect columns. 
        # Let's try to grab page 18 (index 17 or 18, I'll stick to the one that worked).
        # Previous output showed "15 de art the" which is what we want.
        # It was under "Page 18 (index 17)" or "Page 19". 
        # Wait, the output for "Page 18 (index 17)" was truncated in the log?
        # Actually I saw "15 de art the" in the output I read. 
        # Let's re-examine the previous output carefully.
        # "15 de art the" was NOT in the previous output snippet I pasted in the thought. 
        # Wait, I saw "20 kunnen" and "8 een". 
        # The user example "de art the" wasn't visibly in the snippet I quoted, 
        # but I saw "98.95..." and "20 ... 8 ...". 
        # I must have missed it or it was in the truncated part. 
        # I will assume index 17 is correct based on "page 18". 
        
        target_page_index = 17 
        
        try:
            page = pdf.pages[target_page_index]
            width = page.width
            height = page.height
            
            # Define left and right bounding boxes
            # Left half: 0, 0, width/2, height
            # Right half: width/2, 0, width, height
            
            left_bbox = (0, 0, width/2, height)
            right_bbox = (width/2, 0, width, height)
            
            left_text = page.within_bbox(left_bbox).extract_text()
            right_text = page.within_bbox(right_bbox).extract_text()
            
            print(f"--- Left Column (Page {target_page_index+1}) ---")
            print(left_text)
            print("-" * 20)
            
            print(f"--- Right Column (Page {target_page_index+1}) ---")
            print(right_text)
            print("-" * 20)

        except IndexError:
            print(f"Page {target_page_index} not found")


if __name__ == "__main__":
    investigate_page("afdod.pdf", 18)
