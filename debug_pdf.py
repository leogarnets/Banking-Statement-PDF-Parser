import pdfplumber
from pathlib import Path

# Configure which PDF to debug
TARGET_PDF = "Visa Statement-2962 2021-01-25.pdf"
PDF_FOLDER = "Raw PDFs"

def main():
    pdf_path = Path(PDF_FOLDER) / TARGET_PDF
    
    if not pdf_path.exists():
        print(f"Error: PDF not found at {pdf_path}")
        return
    
    print(f"{'='*80}")
    print(f"Debugging: {TARGET_PDF}")
    print('='*80)
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                text = page.extract_text()
                print(f"\n--- PAGE {page_num} ---\n")
                print(text)
                print(f"\n--- END PAGE {page_num} ---\n")
    except Exception as e:
        print(f"Error reading PDF: {e}")

if __name__ == "__main__":
    main()
