import fitz  # PyMuPDF library for reading PDFs
import os    # for working with files and folders
import re    # for cleaning text using regular expressions

INPUT_FOLDER = "data/raw"
OUTPUT_FOLDER = "data/processed"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

#FUNCTION 1 — CLEAN TEXT
#Removes noise like extra spaces, page numbers, garbage chars
def clean_text(text):
    #Remove extra spaces
    text = re.sub(r' +', ' ', text)

    #Remove garbage metadata lines 
    text = re.sub(r'.*by\s+\w+.*PC-\d+.*', '', text, flags=re.IGNORECASE)
    text = re.sub(r'L&J[-—]+.*', '', text)

    #Remove lines with only dashes
    text = re.sub(r'^[\s\-—]+$', '', text, flags=re.MULTILINE)

    #Remove page markers we added
    text = re.sub(r'--- Page \d+ ---', '', text)

    #Remove more than 2 consecutive newlines
    text = re.sub(r'\n{3,}', '\n\n', text)

    #Remove page number patterns
    text = re.sub(r'\bPage\s+\d+\b', '', text, flags=re.IGNORECASE)
    text = re.sub(r'-\s*\d+\s*-', '', text)
    text = re.sub(r'^\s*\d+\s*$', '', text, flags=re.MULTILINE)

    #Strip leading/trailing whitespace
    text = text.strip()

    return text

#EXTRACT TEXT FROM ONE PDF
#Opens a PDF file and extracts text from every page
def extract_text_from_pdf(pdf_path):
    """
    Opens a PDF file and extracts all text from it.
    Goes through each page one by one and collects text.
    """
    print(f"  Opening PDF: {pdf_path}")

    #Open the PDF file
    doc = fitz.open(pdf_path)

    #This will hold all extracted text
    full_text = ""

    total_pages = len(doc)
    print(f"  Total pages: {total_pages}")

    for page_num in range(total_pages):

        # Get the page object
        page = doc[page_num]

        # Extract text from this page
        page_text = page.get_text()

        #Add a page marker so we know where each page starts
        #This helps with debugging later
        full_text += f"\n\n--- Page {page_num + 1} ---\n\n"

        # Add the page text to our full text
        full_text += page_text

    doc.close()
    print(f"  Extracted {len(full_text)} characters of raw text")

    return full_text



#PROCESS ALL PDFS
#Goes through every PDF in input folder and processes it

def process_all_pdfs():
    """
    Main function that:
    Finds all PDF files in the input folder
    Extracts text from each one
    Cleans the text
    Saves it as a .txt file in the output folder
    """

    #list of all PDF files
    pdf_files = [f for f in os.listdir(INPUT_FOLDER) if f.endswith('.pdf')]

    print(f"\n✅ Found {len(pdf_files)} PDF files: {pdf_files}")
    print()

    # Loop through each PDF file
    for pdf_filename in pdf_files:

        print(f"📄 Processing: {pdf_filename}")

        #Build full path to the PDF file
        pdf_path = os.path.join(INPUT_FOLDER, pdf_filename)

        #Step 1—Extract raw text from PDF
        raw_text = extract_text_from_pdf(pdf_path)

        #Step 2—Clean the extracted text
        cleaned_text = clean_text(raw_text)

        #Step 3—Create output filename
        output_filename = pdf_filename.replace('.pdf', '.txt')
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)

        # Step 4 — Save cleaned text to file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(cleaned_text)

        print(f"  Saved to: {output_path}")
        print(f"  Final text size: {len(cleaned_text)} characters")
        print()

    
    print(f"ALL DONE! Processed {len(pdf_files)} files")
    print(f"Cleaned text files in: {OUTPUT_FOLDER}")
    
if __name__ == "__main__":
    process_all_pdfs()