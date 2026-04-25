import os       
import json     
import re       #for pattern matching to find articles/sections


INPUT_FOLDER = "data/processed"
OUTPUT_FOLDER = "data/chunks"
os.makedirs(OUTPUT_FOLDER, exist_ok=True)


CHUNK_SIZE = 1500
CHUNK_OVERLAP = 200

#DOCUMENT METADATA
#This tells our script what each file is about
#So every chunk gets proper source information

DOCUMENT_METADATA = {
    "const-1973.txt": {
        "source": "Constitution of Pakistan 1973",
        "type": "constitution",
        "year": 1973,
        "country": "Pakistan"
    },
    "const-1962.txt": {
        "source": "Constitution of Pakistan 1962",
        "type": "constitution",
        "year": 1962,
        "country": "Pakistan"
    },
    "const-1956.txt": {
        "source": "Constitution of Pakistan 1956",
        "type": "constitution",
        "year": 1956,
        "country": "Pakistan"
    },
    "ppc.txt": {
        "source": "Pakistan Penal Code 1860",
        "type": "criminal_law",
        "year": 1860,
        "country": "Pakistan"
    },
    "crpc.txt": {
        "source": "Code of Criminal Procedure 1898",
        "type": "criminal_procedure",
        "year": 1898,
        "country": "Pakistan"
    },
    "mvo_1965.txt": {
        "source": "Motor Vehicles Ordinance 1965",
        "type": "traffic_law",
        "year": 1965,
        "country": "Pakistan"
    },
    "mvr_1969.txt": {
        "source": "Motor Vehicles Rules 1969",
        "type": "traffic_law",
        "year": 1969,
        "country": "Pakistan"
    },
    "nhso_2000.txt": {
        "source": "National Highway Safety Ordinance 2000",
        "type": "traffic_law",
        "year": 2000,
        "country": "Pakistan"
    },
    "nhso_fines_2019.txt": {
        "source": "Revised Traffic Fines Schedule 2019",
        "type": "traffic_fines",
        "year": 2019,
        "country": "Pakistan"
    },
}
#LOAD TEXT FILE
#simply reads a txt file and returns its content
def load_text_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()

#dETECT ARTICLE/SECTION HEADING
#checks if a line looks like an article or section heading
def is_heading(line):
    """
    Returns True if the line looks like a legal article
    or section heading. This helps us chunk smarter —
    preferring to split at article boundaries.
    """

    if re.match(r'^(Article|ARTICLE|Art\.?)\s+\d+', line.strip()):
        return True

    if re.match(r'^(Section|SECTION|Sec\.?)\s+\d+', line.strip()):
        return True

    if re.match(r'^\d+\.\s', line.strip()):
        return True

    return False

#SMART CHUNKING
#Splits text into overlapping chunks
#Tries to split at article/section boundaries when possible

def split_into_chunks(text, metadata):
    """
    Splits a large text into smaller chunks with overlap.
    Each chunk gets metadata attached so we know where it came from.
    
    Returns a list of chunk dictionaries 
    """

    chunks = []       #will store all chunks
    chunk_id = 1      #unique ID for each chunk
    start = 0         #where current chunk starts in text

    print(f"  Total text length: {len(text)} characters")

    #keep making chunks until we reach end of text
    while start < len(text):

        #where this chunk ends
        end =start+CHUNK_SIZE

        #if end goes beyond text length, just take until end
        if end>=len(text):
            chunk_text= text[start:]

        else:
            #try to find a smart split point near the end
            #look for article/section heading near the end boundary
            #this makes chunks more meaningful

            # Extract the region around our split point
            search_region = text[end - 300: end + 300]
            search_lines = search_region.split('\n')

            smart_split = None

            #look for a heading in this region
            for i, line in enumerate(search_lines):
                if is_heading(line):
                    #calculate actual position of this heading in full text
                    before_region = text[end - 300: end - 300 +
                                        sum(len(l) + 1 for l in search_lines[:i])]
                    smart_split = end - 300 + len(before_region)
                    break

            if smart_split and smart_split > start:
                end = smart_split
            
            chunk_text = text[start:end]

        #skip empty or very small chunks (less than 100 chars)
        if len(chunk_text.strip())>100:

            #build the chunk dictionary with text + metadata
            chunk = {
                "chunk_id": chunk_id,
                "source": metadata["source"],
                "type": metadata["type"],
                "year": metadata["year"],
                "country": metadata["country"],
                "text": chunk_text.strip(),
                "char_count": len(chunk_text.strip())
            }
            chunks.append(chunk)
            chunk_id +=1

        #move start forward by CHUNK_SIZE minus OVERLAP
        #the overlap means next chunk repeats last 200 chars
        #this ensures no important text is lost at boundaries
        start =end-CHUNK_OVERLAP

    return chunks

#PROCESS ALL TXT FILES
#goes through every txt file and chunks it
def process_all_files():
    """
    Main function that:
    1. Finds all txt files in processed folder
    2. Loads each file
    3. Splits into chunks
    4. Saves chunks as JSON file
    """
    txt_files = [f for f in os.listdir(INPUT_FOLDER) if f.endswith('.txt')]

    if not txt_files:
        print(f"No txt files found in '{INPUT_FOLDER}'!")
        return

    print(f"\nFound {len(txt_files)} text files: {txt_files}")
    print()
    total_chunks = 0
    for txt_filename in txt_files:
        print(f"Chunking: {txt_filename}")

        # Get metadata for this file
        metadata = DOCUMENT_METADATA.get(txt_filename, {
            "source": txt_filename.replace('.txt', ''),
            "type": "unknown",
            "year": 0,
            "country": "Pakistan"
        })
        #Load the text file
        filepath = os.path.join(INPUT_FOLDER, txt_filename)
        text = load_text_file(filepath)

        #Split into chunks
        chunks = split_into_chunks(text, metadata)

        output_filename = txt_filename.replace('.txt', '_chunks.json')
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(chunks, f, ensure_ascii=False, indent=2)

        print(f"Created {len(chunks)} chunks")
        print(f"Saved to: {output_path}")
        print()

        total_chunks += len(chunks)

    
    print(f"ALL DONE!")
    print(f"Total chunks created: {total_chunks}")
    print(f"Check your chunks in: {OUTPUT_FOLDER}")
  
if __name__ == "__main__":
    process_all_files()