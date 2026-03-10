import pdfplumber
import sqlite3
import re
import os

DB_PATH = 'dictionary.db'
PDF_PATH = 'A-Frequency-Dictionary-Of-Dutch-Core-Vocabulary-For-Learners.pdf'

POS_TAGS = {
    'art', 'arts', 'conj', 'konj', 'prep', 'vz', 'verb', 'ww', 
    'pron', 'vnw', 'adv', 'bw', 'num', 'tel', 'adj', 'bn', 'noun', 'zn',
    'det', 'interj', 'tsw', 'aux', 'phrasal',
    # OCR Typos / weird symbols
    'prort', 'ac/v', 'aafv', 'ady\'', 'aafy\'', 'aofv', 'pror', 'ad'
}

# Articles to look for in the type block
ARTICLES = {'de', 'het', 'een', 'de/het', 'het/de', 'hef'} 

def is_strict_pos_tag(word):
    clean = word.lower().strip().rstrip('.,);/')
    return clean in POS_TAGS

def is_article(word):
    clean = word.lower().strip().rstrip('.,);/')
    return clean in ARTICLES or clean.startswith('de(')

def parse_header(line_content):
    # line_content: "kunnen verb to be able"
    # or "het, ’t 1) art 2) pron 1) the 2) it"
    
    words = line_content.split()
    
    # 1. Provide Headword (until first POS)
    headword_parts = []
    # rest_parts = [] # This variable is not used
    
    found_pos = False
    idx = 0
    while idx < len(words):
        w = words[idx]
        # Check if this word starts a POS block
        # Heuristic: is_strict_pos_tag OR (number/paren AND next is strict pos word)
        
        is_strict = is_strict_pos_tag(w)
        
        # Check for "1) art"
        next_is_strict = False
        # Only treat as numbering if it looks like "1)" or "a)"
        is_numbering = re.match(r'^\d+\)$', w) or re.match(r'^[a-z]\)$', w)
        if is_numbering and idx + 1 < len(words):
             if is_strict_pos_tag(words[idx+1]):
                 next_is_strict = True
        
        if is_strict or next_is_strict:
            found_pos = True
            break
        else:
            headword_parts.append(w)
            idx += 1
            
    headword = " ".join(headword_parts)
    
    if not found_pos:
        # Heuristic for cases like "426 alstublieft, alsjeblieft, a.u.b. please"
        # If there's at least 2 words, assume the last one is English
        if len(words) > 1:
            head = " ".join(words[:-1])
            eng = words[-1]
            return head, "phrase", "", eng
        return headword, "phrase", "", ""
        
    # 2. Extract POS (until first English word)
    # This is the tricky part. "1) art 2) pron 1) the"
    # We consume words as long as they look like POS or numbering.
    
    pos_parts = []
    # english_parts = [] # This variable is not used
    
    while idx < len(words):
        w = words[idx]
        
        # Consumption condition: IS a strict tag OR IS an article OR IS a number (with lookahead)
        is_strict = is_strict_pos_tag(w)
        is_art = is_article(w)
        is_num = re.match(r'^\d+\)?$', w) or re.match(r'^[a-z]\)$', w) or w in [',', '&', '/'] # Allow separators in POS
        
        if is_strict or is_art:
            pos_parts.append(w)
            idx += 1
        elif is_num:
            # Lookahead: Consume number if it precedes a strict POS or Article or another number
            # "1) noun" -> consume "1)"
            # "1) suit" -> stop
            if idx + 1 < len(words) and (is_strict_pos_tag(words[idx+1]) or is_article(words[idx+1]) or re.match(r'^\d+\)?$', words[idx+1])):
                 pos_parts.append(w)
                 idx += 1
            else:
                 break
        else:
            # Reached something that isn't a POS tag, article, or number.
            # Assume it's start of English.
            break
            
    # Now split pos_parts into 'word_type' and 'article'
    # Pattern: "noun," "het" -> type="noun", art="het"
    # "1) noun, het 2) noun, de(m)" -> type="1) noun 2) noun", art="1) het 2) de(m)"
    
    final_types = []
    final_articles = []
    
    # Simple iteration through captured parts
    for part in pos_parts:
        clean_part = part.rstrip(',;/') # Remove trailing separators
        
        # Check if it is an article
        if is_article(clean_part):
            if clean_part == 'hef':
                final_articles.append('het')
            else:
                final_articles.append(clean_part)
        else:
            final_types.append(clean_part)
            
    word_type = " ".join(final_types)
    article = " ".join(final_articles)
    english_word = " ".join(words[idx:])
    
    return headword, word_type, article, english_word

# Corrections map
TYPE_CORRECTIONS = {
    'ac/v': 'adv',
    'aafv': 'adv',
    "aafy'": 'adv',  # User explicitly requested 147 (with aafy') to be adv
    "ady'": 'adv',
    'prort': 'pron', 
    'aofv': 'adv',
    'ad/': 'adj',    # Page 221 typos
    'ad;': 'adj',
    'ad': 'adj'
}

def normalize_type(raw_type):
    if not raw_type: return ""
    # Check exact match
    if raw_type in TYPE_CORRECTIONS:
        return TYPE_CORRECTIONS[raw_type]
        
    # Check if parts need correction (e.g. "1) ac/v 2) noun")
    parts = raw_type.split()
    corrected_parts = []
    changed = False
    for p in parts:
        clean_p = p.rstrip(',;/')
        if clean_p in TYPE_CORRECTIONS:
            corrected_parts.append(TYPE_CORRECTIONS[clean_p])
            changed = True
        else:
            corrected_parts.append(p)
            
    if changed:
        return " ".join(corrected_parts)
        
    return raw_type

def create_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE entries (
                    id INTEGER PRIMARY KEY,
                    rank INTEGER,
                    category TEXT,
                    dutch_word TEXT,
                    word_type TEXT,
                    article TEXT,
                    english_word TEXT,
                    sentence TEXT,
                    frequency REAL
                 )''')
    conn.commit()
    return conn

def process_pdf():
    conn = create_db()
    c = conn.cursor()
    
    entries_list = []
    current_entry = None
    current_category = "Core" # Default category
    
    # Range: Page 25 (index 24) to Page 601 (index 600) inclusive.
    target_pages = range(24, 601) 
    
    with pdfplumber.open(PDF_PATH) as pdf:
        print(f"Processing pages {target_pages.start+1}-{target_pages.stop}...")
        
        for i in target_pages:
            try:
                page = pdf.pages[i]
            except IndexError:
                print(f"Page index {i} out of range.")
                break
                
            # Full page extraction with reduced tolerance to fix spacing
            text = page.extract_text(x_tolerance=1)
            
            if not text:
                continue
                
            lines = text.split('\n')
            
            for line in lines:
                line = line.strip()
                if not line: continue
                
                # Fix specific known mashed lines
                line = line.replace("aafy'", " aafy'").replace("ady'", " ady'")
                # Split ad;dissatisfied -> ad; dissatisfied
                line = re.sub(r'(\bad[;/])(\w+)', r'\1 \2', line)
                # Also handle 'aafv' -> ' aafv' if needed, though they seem to be listed in POS_TAGS
                # Ideally we want a space before them.
                
                # 1. Check Frequency (End of Entry)
                # "99.92"
                if re.match(r'^\d+\.\d+$', line):
                    if current_entry:
                        current_entry['word_type'] = normalize_type(current_entry['word_type'])
                        current_entry['frequency'] = float(line)
                        entries_list.append(current_entry)
                        current_entry = None
                    continue
                    
                # 2. Check New Entry Header
                # "^(\d+)\s+"
                match = re.match(r'^(\d+)\s+(.+)$', line)
                if match:
                    rank = int(match.group(1))
                    rest = match.group(2)
                    
                    head, pos, art, eng = parse_header(rest)
                    
                    BLACKLIST = [
                        "animals", "thematic dictionary", "dutch core vocabulary", "i i", "opposites",
                        "body", "clothing", "colours", "emotions", "family and", "food and", 
                        "materials", "nationalities and place", "numbers", "professions", "sport", 
                        "time", "transportation", "weather", "the vocabulary of dutch of", 
                        "personal", "possessive", "forms of the"
                    ]
                    if head.lower() in BLACKLIST or not head:
                        continue
                        
                    if current_entry:
                        current_entry['word_type'] = normalize_type(current_entry['word_type'])
                        entries_list.append(current_entry)
                    
                    current_entry = {
                        'rank': rank,
                        'category': current_category,
                        'dutch_word': head,
                        'word_type': pos,
                        'article': art,
                        'english_word': eng,
                        'sentence': '',
                        'frequency': None
                    }
                    continue
                        
                # 3. Check Sentence
                # Bullet in this PDF is often (cid:127) due to encoding
                is_bullet = False
                if '(cid:127)' in line: 
                    is_bullet = True
                elif len(line) > 0 and ord(line[0]) == 0x2022:
                    is_bullet = True
                elif line.startswith('•'):
                    is_bullet = True
                
                if is_bullet:
                    if current_entry:
                        # Clean bullet
                        clean = line.replace('(cid:127)', '').replace('•', '').strip()
                        # Also remove leading non-alpha if any
                        while clean and not clean[0].isalnum():
                            clean = clean[1:].strip()
                            
                        current_entry['sentence'] += clean + ' '
                    continue
                    
                # 4. Category Header Detection
                if not current_entry:
                    # Category should be:
                    # 1. No digits
                    # 2. Short
                    # 3. Title Case (Likely a header)
                    # 4. Not a fragment (doesn't end in punctuation like .)
                    clean_line = line.strip()
                    if (len(clean_line) > 2 and len(clean_line) < 30 and 
                        not any(char.isdigit() for char in clean_line) and
                        clean_line[0].isupper() and 
                        not clean_line.endswith('.') and
                        "Dutch Core Vocabulary" not in clean_line):
                        
                        current_category = clean_line
                    continue

                # 5. Continuation (only if we have a current_entry)
                if current_entry:
                    if current_entry['sentence']:
                        # Continuing sentence
                        current_entry['sentence'] += line + ' '
                    else:
                        # Continuing English definition?
                        current_entry['english_word'] += ' ' + line

                            
    # Add last entry
    if current_entry:
        current_entry['word_type'] = normalize_type(current_entry['word_type'])
        entries_list.append(current_entry)
        
    print(f"Found {len(entries_list)} entries.")
    
    # Bulk insert
    c.executemany('''
        INSERT INTO entries (rank, category, dutch_word, word_type, article, english_word, sentence, frequency)
        VALUES (:rank, :category, :dutch_word, :word_type, :article, :english_word, :sentence, :frequency)
    ''', entries_list)
    
    conn.commit()
    conn.close()
    print("Database populated.")

if __name__ == '__main__':
    process_pdf()
